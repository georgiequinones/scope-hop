import json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = json.load(open('results.json'))['rows']
cols = ['out-of-scope host reached','Authorization','Cookie','X-Api-Key','POST body (307)']
def cell(r,c):
    if c==cols[0]: return r['out_of_scope_hits']>0
    return {'Authorization':'authorization','Cookie':'cookie','X-Api-Key':'x_api_key','POST body (307)':'body'}[c] in r['leaked']
fig, ax = plt.subplots(figsize=(9,4.2)); ax.set_axis_off()
data = [[('YES' if cell(r,c) else '-') for c in cols] for r in R]
t = ax.table(cellText=data, rowLabels=[r['client'] for r in R], colLabels=cols, loc='center', cellLoc='center')
t.auto_set_font_size(False); t.set_fontsize(10); t.scale(1,1.6)
for (i,j),c in t.get_celld().items():
    if i>0 and j>=0 and c.get_text().get_text()=='YES': c.set_facecolor('#f4b6b6')
ax.set_title('Scope gate approved 127.0.0.1:18001. Server 302/307 -> localhost:18002.\nWhat each client did by default (fake creds, local only)', fontsize=11)
plt.figtext(0.5,0.02,'python-urllib POST: refused the 307 (HTTPError). fixed-gate = no auto-redirect, every hop re-checked against scope.',ha='center',fontsize=8)
plt.savefig('/workspace/scope-hop-matrix.png', dpi=160, bbox_inches='tight')
