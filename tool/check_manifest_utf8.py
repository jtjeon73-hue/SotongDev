from pathlib import Path
b = Path('web/manifest.json').read_bytes()
text = b.decode('utf-8')
desc = text.split('"description": "')[1].split('"')[0]
print('DESC:', desc)
print('BYTES:', desc.encode('utf-8')[:40].hex())
assert '개발자' in desc
assert '학습' in desc
print('UTF8_OK')
