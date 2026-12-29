import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const req=createRequire(process.env.NM+'/x.js');
const imp=n=>import(pathToFileURL(req.resolve(n)).href);
const {NodeIO}=await imp('@gltf-transform/core');
const {ALL_EXTENSIONS,EXTMeshoptCompression}=await imp('@gltf-transform/extensions');
const {MeshoptEncoder}=await imp('meshoptimizer');
await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.encoder':MeshoptEncoder});
const doc=await io.read('../generatore/cache/portali.glb');
const {quantize,reorder}=await imp('@gltf-transform/functions');
await doc.transform(reorder({encoder:MeshoptEncoder}),quantize({
  quantizePosition:16,quantizeNormal:12,quantizeTexcoord:16
}));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});
await io.write('data/portali.glb',doc);
