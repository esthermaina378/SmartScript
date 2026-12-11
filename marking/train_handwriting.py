import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

# Prepare images
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor()
])

# Load our dataset
dataset = datasets.ImageFolder(
    "marking/dataset",
    transform=transform
)

# Display image information
print("Images loaded successfully!")
print("Total images:", len(dataset))
print("Categories:", dataset.classes)

# Load images in batches
loader = DataLoader(dataset, batch_size=2, shuffle=True)

# Test loading
images, labels = next(iter(loader))

print("Image batch shape:", images.shape)
print("Labels:", labels)
