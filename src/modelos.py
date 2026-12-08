"""Candidatos con ResNet18, disponibles con el grupo de dependencias vision."""

from copy import deepcopy
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from PIL import Image, ImageOps
from sklearn.linear_model import Ridge
from sklearn.metrics import make_scorer
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler

from src.metrica import SEMILLA, W, emd

try:
    import timm
    import torch
    from torch import nn
    from torch.utils.data import DataLoader, Dataset
    from torchvision import transforms
except ImportError as exc:
    raise ImportError("Instala el grupo vision para ejecutar los modelos.") from exc


def dispositivo() -> str:
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def resnet18(*, preentrenado: bool = True, cache: Path | None = None) -> nn.Module:
    """Carga el punto de partida común de los dos candidatos."""
    return timm.create_model(
        "resnet18.a1_in1k", pretrained=preentrenado, num_classes=0, cache_dir=cache
    )


def _transformacion(*, aumentar: bool) -> transforms.Compose:
    operaciones = (
        [
            transforms.RandomResizedCrop(224, scale=(0.7, 1.0)),
            transforms.RandomHorizontalFlip(),
            transforms.RandomVerticalFlip(),
            transforms.RandomRotation(15),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        ]
        if aumentar
        else [transforms.Resize((224, 224))]
    )
    return transforms.Compose(
        [
            *operaciones,
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ]
    )


class _Fotos(Dataset):
    def __init__(self, rutas: list[Path], objetivos: NDArray | None = None) -> None:
        self.rutas = rutas
        self.objetivos = objetivos
        self.transformacion = _transformacion(aumentar=objetivos is not None)

    def __len__(self) -> int:
        return len(self.rutas)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor | int]:
        with Image.open(self.rutas[index]) as original:
            foto = self.transformacion(ImageOps.exif_transpose(original).convert("RGB"))
        objetivo = self.objetivos
        if objetivo is None:
            return foto, index
        return foto, torch.as_tensor(objetivo[index], dtype=torch.float32)


@torch.inference_mode()
def predecir_fotos(
    modelo: nn.Module, rutas: list[Path], equipo: str, lote: int = 16
) -> NDArray:
    """Extrae embeddings o curvas sin aumentos, en el orden de las fotos."""
    modelo.eval().to(equipo)
    cargador = DataLoader(_Fotos(rutas), batch_size=lote)
    return np.concatenate(
        [modelo(fotos.to(equipo)).cpu().numpy() for fotos, _ in cargador]
    )


def agregar_fotos(valores: NDArray, ids: pd.Series) -> pd.DataFrame:
    """Promedia las salidas de las fotos de cada suelo."""
    return (
        pd.DataFrame(valores, index=pd.Index(ids, name="sample_id"))
        .groupby(level=0)
        .mean()
    )


def curvas_validas(predicciones: NDArray) -> NDArray:
    """Acota las curvas, elimina descensos y fija su cierre en 100."""
    if not np.isfinite(predicciones).all():
        raise ValueError("El modelo produjo predicciones no finitas.")
    curvas = np.maximum.accumulate(np.clip(predicciones, 0.0, 100.0), axis=1)
    curvas[:, -1] = 100.0
    return curvas


def _emd_ridge(real: NDArray, predicciones: NDArray) -> float:
    return emd(real, curvas_validas(predicciones))


def crear_ridge(alpha: float = 1.0) -> Pipeline:
    """Usa el mismo escalado para la validación y el ajuste final."""
    return make_pipeline(StandardScaler(), Ridge(alpha=alpha))


def ajustar_ridge(atributos: pd.DataFrame, objetivos: pd.DataFrame) -> GridSearchCV:
    """Selecciona alpha por EMD con datos del fold externo de entrenamiento."""
    busqueda = GridSearchCV(
        crear_ridge(),
        {"ridge__alpha": [0.1, 1.0, 10.0, 100.0]},
        cv=KFold(4, shuffle=True, random_state=SEMILLA),
        scoring=make_scorer(_emd_ridge, greater_is_better=False),
    )
    return busqueda.fit(atributos, objetivos)


class ResNetCurvas(nn.Module):
    """Ajusta layer4 y una cabeza de incrementos de masa positivos."""

    def __init__(self, extractor: nn.Module) -> None:
        super().__init__()
        self.backbone = deepcopy(extractor)
        self.cabeza = nn.Linear(512, 11)
        for nombre, parametro in self.backbone.named_parameters():
            parametro.requires_grad_(nombre.startswith("layer4."))

    def forward(self, fotos: torch.Tensor) -> torch.Tensor:
        logits = self.cabeza(self.backbone(fotos))
        inicio = torch.sigmoid(logits[:, :1]) * 100
        incrementos = torch.softmax(logits[:, 1:], dim=1) * (100 - inicio)
        intermedios = inicio + torch.cumsum(incrementos[:, :-1], dim=1)
        return torch.cat(
            [inicio, intermedios.clamp(max=100), torch.full_like(inicio, 100)], dim=1
        )


def ajustar_layer4(
    extractor: nn.Module,
    rutas: list[Path],
    objetivos: NDArray,
    equipo: str,
    *,
    semilla: int,
    epocas: int = 20,
    lote: int = 16,
) -> ResNetCurvas:
    """Entrena un modelo nuevo únicamente con las fotos del fold de ajuste."""
    torch.manual_seed(semilla)
    modelo = ResNetCurvas(extractor).to(equipo)
    cargador = DataLoader(_Fotos(rutas, objetivos), batch_size=lote, shuffle=True)
    entrenables = [p for p in modelo.backbone.parameters() if p.requires_grad]
    optimizador = torch.optim.AdamW(
        [
            {"params": entrenables, "lr": 1e-5},
            {"params": modelo.cabeza.parameters(), "lr": 1e-3},
        ],
        weight_decay=1e-4,
    )
    pesos = torch.as_tensor(W, dtype=torch.float32, device=equipo)
    modelo.train()
    for capa in modelo.backbone.modules():
        if isinstance(capa, nn.BatchNorm2d):
            capa.eval()

    for _ in range(epocas):
        for fotos, real in cargador:
            optimizador.zero_grad(set_to_none=True)
            error = (modelo(fotos.to(equipo))[:, :-1] - real.to(equipo)[:, :-1]).abs()
            (error * pesos).sum(dim=1).mean().backward()
            optimizador.step()
    return modelo
