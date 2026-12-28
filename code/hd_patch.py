# Patch for honestdid 0.1.1 (PyPI, Python port of HonestDiD) under numpy >= 2:
# float() on 1x1 arrays raises TypeError. Replace bare float(...) calls with a scalar-safe helper.
import re, sys, honestdid.core as c
p=c.__file__; s=open(p).read()
if '_sf(' not in s:
    s=re.sub(r'(?<![\w.])float\(', '_sf(', s)
    s=s.replace("import torch\n","import torch\nimport builtins as _bi\ndef _sf(x):\n    import numpy as _np\n    a=_np.asarray(x.detach().numpy() if hasattr(x,'detach') else x)\n    return _bi.float(a.reshape(-1)[0]) if a.size==1 else _bi.float(x)\n",1)
    open(p,'w').write(s); print('patched',p)
