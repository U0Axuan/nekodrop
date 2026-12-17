import re,sys
from pathlib import Path
n=int(sys.argv[1])
if not 0<n<=65535: raise ValueError(n)
core=Path('rust/crates/nekodrop-core/src')
p=core/'updater.rs'
s=p.read_text()
assert s.count('zheznanohana/nekodrop')>=6 and 'update-cache.json' in s and 'verify_file_sha256' in s
s=s.replace('zheznanohana/nekodrop','U0Axuan/nekodrop').replace('update-cache.json','update-cache-ac3165.json')
assert 'https://api.github.com/repos/U0Axuan/nekodrop/releases' in s
p.write_text(s)
p=core/'platform_hooks.rs'
s=p.read_text()
v=re.search(r'pub const APP_VERSION: &str = "(\d+\.\d+\.\d+)";',s)[1]
new=f'{v}.{n}'
p.write_text(s.replace(f'APP_VERSION: &str = "{v}"',f'APP_VERSION: &str = "{new}"'))
p=Path('installer/nekodrop.iss')
s=p.read_text()
assert f'#define AppVersion "{v}"' in s
p.write_text(s.replace(f'#define AppVersion "{v}"',f'#define AppVersion "{new}"'))
for f in ('install','report'):
 s=Path(f'installer/{f}.ps1').read_text()
 assert s.count("'8086:3165' =")==1 and "'8086:3165' = @('lan-share-only'" in s
assert 'if ($hasUnified -and -not $lanShareOnly)' in Path('installer/install.ps1').read_text()
assert 'lan-share-only' in Path('rust/crates/nekodrop-gpui/src/quick.rs').read_text()
print(new)
cli=Path('rust/crates/nekodrop-cli/src/lib.rs')
s=cli.read_text()
assert f'APP_VERSION != "{v}"' in s
cli.write_text(s.replace(f'APP_VERSION != "{v}"',f'APP_VERSION != "{new}"'))
