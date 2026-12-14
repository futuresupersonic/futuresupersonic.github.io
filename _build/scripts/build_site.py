# Build futuresupersonic.github.io/how-i-work/ from the rock map artifact sources.
D='/home/claude/futuresupersonic.github.io/how-i-work'
css=open('/home/claude/rockfix/site_nav_css.txt').read();nav=open('/home/claude/rockfix/site_nav_html.txt').read()
mm={'2f782de608f61c341958886ec15bd23e':'scan_plants.glb','300f7493b4d5a1e36994a2f43ec28b2c':'scan_rocks.glb','bff8ffe05425528aa20ec25155902a61':'scan_flowers.glb','2f776180e19e830429efecf3416f85da':'scan_stones.glb','596ac301b3ede87b7a95ab73a75fd34a':'birds.glb',
'56e794421633b708b7120501c2841015':'soil_diff.jpg','80513f8d64016a42f2c2518f423eca8e':'soil_nor.jpg','6e4c47e2ce18077892144caa0173db33':'bark_diff.jpg','0212dde177c4c7960e0d3d77d365aea7':'bark_nor.jpg',
'283cbb329be34d1c92a8c09e7249efb4':'alpha_grass_medium_01.webp','8e893a5c6eccc8cc58643c5ada482b93':'alpha_dandelion_01.webp','b23f327ada4db8edddedd22cdc49d952':'alpha_shrub_03.webp','fa7c3dfa207d0352d0f00a988de74730':'alpha_weed_plant_02.webp','738d114799a7769537370c9ecf981275':'alpha_flower_heliophila.webp'}
s=open('/home/claude/rockmap/meadow/index.html').read()
for k,v in mm.items():s=s.replace('/_blob/'+k,v)
assert '/_blob/' not in s
open(D+'/meadow/index.html','w').write(s)
s=open('/home/claude/rockmap/index.html').read().replace('/_blob/ba67067f2932775a7c9777c75965a9a3','flowerrockE.glb').replace('/_blob/2f782de608f61c341958886ec15bd23e','meadow/scan_plants.glb').replace('/_blob/283cbb329be34d1c92a8c09e7249efb4','meadow/alpha_grass_medium_01.webp')
assert '/_blob/' not in s
i=s.index('</style></head><body>');s=s[:i]+css+s[i:]
s=s.replace('</style></head><body>\n','</style></head><body>\n'+nav,1)
assert 'class="snav"' in s
import re
s=re.sub(r'<title>[^<]*</title>','<title>process — how I think — benjamin lemar</title>',s,1)
open(D+'/index.html','w').write(s);print('built')
