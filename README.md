# Ubuntu Server ISO 修改工程

`patch_iso.py` 和 `work/` 保存镜像修改脚本和 GRUB 配置。原版 `live-server` 和修改版 `idrac-iommu-off` 共用 Release 中的 16 个二进制分片，`iso-manifest.json` 保存差异和 SHA-256。

从本仓库的 `iso-images-20261207` Release 下载所有分片到同一目录，然后用 Python 3.11 或更新版本还原两份镜像。

```powershell
python restore_iso.py .\parts .\restored
```

脚本会检查各分片和两份还原镜像的 SHA-256。
