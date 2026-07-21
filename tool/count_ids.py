# count prefixes
from pathlib import Path
import re
from collections import Counter
ids = []
for p in Path('lib/data').rglob('lessons.dart'):
    t = p.read_text(encoding='utf-8')
    for m in re.finditer(r"^\s+id: '([^']+)',\s*$", t, re.M):
        ids.append(m.group(1))
c = Counter(i.split('-')[0] for i in ids)
print(c.most_common(50))
print('total lessons', len(ids))
