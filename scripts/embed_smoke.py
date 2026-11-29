from triageforge.retrieval import _norm, embed_texts

texts = ['powershell.exe -NoProfile -EncodedCommand RwBlAHQALQBEAGEAdABlAA==',
         'pwsh -enc JABhAD0AMQA7ACAAdwByAGkAdABlAC0AaABvAHMAdAAgACQAYQA=',
         'whoami /all']
v = _norm(embed_texts(texts))
print('dimension:', v.shape[1])
print('encoded vs encoded:', float(v[0] @ v[1]))
print('encoded vs whoami :', float(v[0] @ v[2]))
