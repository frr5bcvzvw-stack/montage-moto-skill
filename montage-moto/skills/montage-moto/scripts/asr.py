import sherpa_onnx as so, soundfile as sf, numpy as np
from scipy.signal import resample_poly
m='m/sherpa-onnx-spleeter-2stems-fp16/'
c=so.OfflineSourceSeparationConfig(model=so.OfflineSourceSeparationModelConfig(spleeter=so.OfflineSourceSeparationSpleeterModelConfig(vocals=m+'vocals.fp16.onnx',accompaniment=m+'accompaniment.fp16.onnx'),num_threads=4))
sp=so.OfflineSourceSeparation(c)
x,sr=sf.read('ref/a44.wav',dtype='float32',always_2d=True)
o=sp.process(sample_rate=sr,samples=np.ascontiguousarray(x.T))
v=o.stems[0].data; sf.write('ref/v.wav',v.T,o.sample_rate); sf.write('ref/acc.wav',o.stems[1].data.T,o.sample_rate)
v16=resample_poly(v.mean(0),16000,o.sample_rate).astype('float32')
d='m/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8/'
r=so.OfflineRecognizer.from_transducer(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',joiner=d+'joiner.int8.onnx',tokens=d+'tokens.txt',num_threads=4,model_type='nemo_transducer')
mix=resample_poly(x.mean(1),16000,sr).astype('float32')
for n,a in (('voc',v16),('mix',mix)):
  for t0,t1 in ((0,22),(33,48)):
    s=r.create_stream(); s.accept_waveform(16000,a[t0*16000:t1*16000]); r.decode_stream(s)
    print(n,t0,' '.join(f'{t}@{t0+z:.2f}' for t,z in zip(s.result.tokens,s.result.timestamps)))
