### GPU TEST ###

import pytest
import torch

def test_gpu_available():
    """Teste la disponibilité du GPU et affiche son nom."""
    assert torch.cuda.is_available(), "Aucun GPU disponible."
    gpu_name = torch.cuda.get_device_name(0)
    assert isinstance(gpu_name, str), "Le nom du GPU doit être une chaîne de caractères."
    print(f"✅ GPU disponible : {gpu_name}")
