# Create backend directory structure
$basePath = "C:\Users\Sevvanthi\Desktop\RS_FOLDER\backend"

$directories = @(
    $basePath,
    "$basePath\models",
    "$basePath\utils",
    "$basePath\routes",
    "$basePath\middleware"
)

foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "Created: $dir"
    }
}

Write-Host "All directories created successfully"
