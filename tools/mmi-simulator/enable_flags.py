"""Copia del simulador con los interruptores internos activados (logs de consola incluidos).
Uso: python3 enable_flags.py <carpeta_simulador_origen> <carpeta_destino>"""
import glob, shutil, sys
src, dst = sys.argv[1], sys.argv[2]
shutil.copytree(src, dst)
f = glob.glob(dst + '/main.*.js')[0]
s = open(f).read()
for k in ['useMockMcp','useMockUsers','useMockOnlineMedia','useNaviFakeServices','useEtcFakeServices',
          'useKombiSyncFakeService','useCarVariantMock','useMockLanguage','useConsoleLogging']:
    s = s.replace(k + ':!1', k + ':!0', 1)
open(f, 'w').write(s)
