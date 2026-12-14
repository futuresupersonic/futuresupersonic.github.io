import json,struct,numpy as np,cv2,sys
def L(f):
  b=open(f,'rb').read();l=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+l]);o=20+l;bl=struct.unpack('<I',b[o:o+4])[0];return J,bytearray(b[o+8:o+8+bl])
B,bb=L(sys.argv[1]);C,cb=L(sys.argv[2]);dark=float(sys.argv[4]) if len(sys.argv)>4 else .55
def raw(J,buf,i):
  a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
  dt={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8,5122:np.int16,5120:np.int8}[a['componentType']]
  return np.frombuffer(bytes(buf),dt,count=a['count']*n,offset=bv.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n),a
def pad():
  while len(bb)%4:bb.append(0)
def add_bytes(data,target=None):
  pad();off=len(bb);bb.extend(data);v={'buffer':0,'byteOffset':off,'byteLength':len(data)}
  if target:v['target']=target
  B['bufferViews'].append(v);return len(B['bufferViews'])-1
def add_acc(arr,a,target):
  bv=add_bytes(arr.tobytes(),target);na={k:a[k] for k in a if k not in('bufferView','byteOffset')};na['bufferView']=bv
  if a['type']!='SCALAR' or True:
    if 'min' in a or a['type']=='VEC3' and arr.dtype==np.float32:
      na['min']=arr.min(0).tolist();na['max']=arr.max(0).tolist()
  na['count']=len(arr);B['accessors'].append(na);return len(B['accessors'])-1
def img(path,mime='image/webp'):
  bv=add_bytes(open(path,'rb').read());B['images'].append({'bufferView':bv,'mimeType':mime,'name':path.split('/')[-1]});return len(B['images'])-1
def tex(i):
  B['textures'].append({'sampler':0,'extensions':{'EXT_texture_webp':{'source':i}}});return len(B['textures'])-1
# textures
d=cv2.imread('/home/claude/rockfix/moss_diff.jpg').astype(np.float32)/255
lin=d**2.2*dark;lum=lin.mean(2,keepdims=True);lin=lum+(lin-lum)*1.25
cv2.imwrite('/home/claude/rockfix/md.webp',(np.clip(lin,0,1)**(1/2.2)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,80])
cv2.imwrite('/home/claude/rockfix/mn.webp',cv2.imread('/home/claude/rockfix/moss_nor.jpg'),[cv2.IMWRITE_WEBP_QUALITY,85])
td=tex(img('/home/claude/rockfix/md.webp'));tn=tex(img('/home/claude/rockfix/mn.webp'))
B['materials'].append({'name':'Moss_Tex','doubleSided':False,'pbrMetallicRoughness':{'baseColorTexture':{'index':td},'metallicFactor':0,'roughnessFactor':.95},'normalTexture':{'index':tn,'scale':1.0}})
mt=len(B['materials'])-1
cn={n['name']:n for n in C['nodes'] if 'name' in n}
for nd in B['nodes']:
  nm=nd.get('name')
  if nm not in('W_Moss','W_MossCap'):continue
  p=C['meshes'][cn[nm]['mesh']]['primitives'][0];attrs={}
  for k,i in p['attributes'].items():
    if nm=='W_MossCap' and k.startswith('COLOR'):continue
    if k=='COLOR_1':continue
    arr,a=raw(C,cb,i);arr=arr.copy()
    if nm=='W_Moss' and k=='COLOR_0':
      arr=np.clip(arr*np.array([3.2,3.0,4.5],np.float32)+np.array([0.01,0.015,0.004],np.float32),0,1).astype(np.float32)
    attrs[k]=add_acc(arr,a,34962)
  ia,a=raw(C,cb,p['indices']);ind=add_acc(ia.copy(),a,34963)
  mat=mt if nm=='W_MossCap' else B['meshes'][nd['mesh']]['primitives'][0]['material']
  B['meshes'].append({'name':nm+'_fix','primitives':[{'attributes':attrs,'indices':ind,'material':mat,'mode':p.get('mode',4)}]})
  nd['mesh']=len(B['meshes'])-1
pad();B['buffers'][0]['byteLength']=len(bb)
js=json.dumps(B,separators=(',',':')).encode();js+=b' '*((4-len(js)%4)%4)
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bb),0x004E4942)+bytes(bb)
open(sys.argv[3],'wb').write(out);print(len(out))
