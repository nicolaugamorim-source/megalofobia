import nbtlib, sys, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
COL={'iron_block':'#d8d8d8','light_gray_concrete':'#8e8e86','light_gray_stained_glass':'#b8c8d0','polished_deepslate':'#48484c','smooth_stone':'#a0a0a0','waxed_copper_grate':'#c06a4a','moss_block':'#5a7a2a','glass':'#d0f0ff','jungle_wood':'#5a4a2a','jungle_leaves':'#2f8f2a','spruce_wood':'#3a2a1a','spruce_leaves':'#2a5a3a','dark_oak_wood':'#3a2a1a','mangrove_wood':'#6a3a2a','packed_ice':'#8fb0f0','blue_ice':'#5f8ff0','snow_block':'#f4f8ff','sandstone':'#d8c890','smooth_sandstone':'#e0d4a0','terracotta':'#a05a40','orange_terracotta':'#b0602a','oak_leaves':'#3a8a2a','azalea_leaves':'#5a9a3a','flowering_azalea_leaves':'#c070b0','dark_oak_leaves':'#2a5a1a','vine':'#3a7a2a','moss_carpet':'#6a9a2a','cave_vines':'#e0a030','cave_vines_plant':'#4a7a2a','iron_bars':'#9a9a9a','waxed_cut_copper':'#c0704a','pearlescent_froglight':'#f0d0e0','smooth_quartz':'#ece8e0','white_concrete':'#f0f0f0','light_blue_stained_glass':'#9fd4ef','waxed_weathered_cut_copper':'#5fa58a','cyan_terracotta':'#56605f','sea_lantern':'#d8f0ee','polished_blackstone':'#2e2a30','daylight_detector':'#3a3f5a','coarse_dirt':'#6b4a30','gravel':'#7a7676','black_concrete_powder':'#1e1e22','tuff':'#6c6c64','rooted_dirt':'#8a6040','magma_block':'#b04010','iron_trapdoor':'#c0c0c0','ochre_froglight':'#f0d080','waxed_copper_bulb':'#c8783a','lightning_rod':'#c8783a','polished_deepslate_stairs':'#48484c','bone_block':'#e8e4d0'}
f=nbtlib.load(sys.argv[1]); pal=[p['Name'].split(':')[1] for p in f['palette']]
sx,sy,sz=[int(v) for v in f['size']]
filled=np.zeros((sx,sz,sy),bool); colors=np.empty((sx,sz,sy),object)
for b in f['blocks']:
    n=pal[b['state']]
    if n=='air' or n.endswith('slab') and False: continue
    if n=='air': continue
    x,y,z=[int(v) for v in b['pos']]
    if y < int(sys.argv[3]) if len(sys.argv)>3 else False: continue
    filled[x,z,y]=True; colors[x,z,y]=COL.get(n,'#6aa04a' if 'azalea' in n or 'grass' in n else '#777777')
fig=plt.figure(figsize=(9,9)); ax=fig.add_subplot(projection='3d')
ax.voxels(filled,facecolors=colors,edgecolor='#00000022')
ax.view_init(elev=22,azim=float(sys.argv[4]) if len(sys.argv)>4 else -60); ax.set_box_aspect((sx,sz,sy)); ax.axis('off')
plt.savefig(sys.argv[2],dpi=90,bbox_inches='tight')
