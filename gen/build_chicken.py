"""Build the hen and the chicken cuts into out/meshes_chicken.bin (loaded only when the shop switches to chicken)."""
import sys, time
sys.path.insert(0, 'gen')
from sdf import Pack
import cow, chicken, cuts, cuts_chicken

t = time.time()
pk = Pack()
cow.build_pieces(pk, h=0.0165, log=lambda *a: None, spec=chicken)
mats = cuts.build_cuts(pk, log=lambda *a: None, reg=cuts_chicken.K)
n = pk.write('out/meshes_chicken.bin', dict(mats=mats))
print('meshes', len(pk.entries), 'verts', sum(e['nv'] for e in pk.entries), 'bytes', n, '%.0fs' % (time.time() - t))
