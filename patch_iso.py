import pycdlib, io, os

ISO = r"D:\os-iso\ubuntu-24.04.5-idrac-iommu-off.iso"
TMP = r"D:\os-iso\work\extracted_grub.cfg"
iso = pycdlib.PyCdlib()
iso.open(ISO, 'r+b')

target = None
for dirpath, dirnames, filenames in iso.walk(iso_path='/'):
    for f in filenames:
        if 'GRUB.CFG' in f.upper():
            base = dirpath if dirpath.endswith('/') else dirpath + '/'
            target = base + f
print("目标:", target)

iso.get_file_from_iso(local_path=TMP, iso_path=target)
orig = open(TMP,'rb').read()
print("原始大小:", len(orig))
print("---- 原始内容 ----")
print(orig.decode('utf-8','replace'))

out = []
for ln in orig.decode('utf-8').split('\n'):
    if 'gfxpayload' in ln:
        continue
    if ln.strip().startswith('linux') and 'vmlinuz' in ln:
        ln = ln.replace('  ---', '  intel_iommu=off ---')
    out.append(ln)
newb = '\n'.join(out).encode('utf-8')
print("修改后大小:", len(newb), "原始:", len(orig))
if len(newb) > len(orig):
    iso.close(); raise SystemExit("超出")
newb += b'\n' * (len(orig) - len(newb))

iso.modify_file_in_place(io.BytesIO(newb), len(newb), iso_path=target)
iso.close()
print("==== 修改完成 ====")
print(newb.decode('utf-8','replace'))
