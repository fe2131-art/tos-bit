#!/usr/bin/env python3
"""Rebuild TOS packages deterministically into dist/."""
KEY='bit'
APP_ID='biturl-fe2131art'
VERSION='1.7.0'
HOST_PORT=19052
PUBLISHER='fe2131-art'
HELP_URL='https://github.com/sjdonado/bit'
OFFICIAL_URL='https://sjdonado.github.io/bit/'
CATEGORY='Utilities'
DISCLOSURE=" Privacy policy: this package stores all application data only in its TOS data folder on this NAS. The packager collects no personal data. Retention period: data is retained only until the user deletes it in the application or uninstalls with data deletion; nothing is retained by the packager. User rights: users can access, correct and delete all of their data at any time through the application and the NAS file manager. Deletion channel: delete the data in the application, remove the app data folder in the NAS file manager, or uninstall with data deletion. Third-party sharing: no data is shared with third parties except as stated in the third-party API disclosure below, and the data actually sent at runtime is limited to what that disclosure states. Security measures: keep the NAS and this application updated, protect the NAS account with a strong password, and use the application on a trusted network as described above. Privacy policy URL: https://github.com/fe2131-art/tos-bit#privacy-policy Licence: packaged unmodified from the official upstream Docker image under the MIT licence; the full licence text and attribution are in the public source repository https://github.com/fe2131-art/tos-bit (upstream-LICENSE.txt) and all trademarks belong to their owners. Third-party API disclosure: this package sends no telemetry and works offline; the user-agent regexes and GeoLite2 country database are bundled in the image and used locally, and the upstream data-file update download (GitHub) is not run by this package and would send no link or click data if an administrator ran it manually. API-only, no web admin page: read the generated admin key from admin-api-key.txt in the app data folder's data subfolder and send it as the X-Api-Key header to http://<NAS>:19052/api/links; short links at http://<NAS>:19052/<slug> redirect publicly by design."

import gzip, hashlib, io, json, re, tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def config_ini(platform):
    cfg={"id":APP_ID,"icon":f"/images/icons/{APP_ID}.svg","publisher":PUBLISHER,"path":"http://${ip}:%d"%HOST_PORT,"exec":True,"open_path":True,"resize":True,"maxmin":True,"width":0,"height":0,"help":HELP_URL,"version":VERSION,"beta":False,"low_version":"TOS7.0","category":[CATEGORY],"depend":["DockerEngine"],"relation":["docker","DockerEngine"],"platform":platform,"official":OFFICIAL_URL,"application_type":"docker","system_id":"","package":"","compose_project":APP_ID,"user":APP_ID,"allow_open_in_mobile":False}
    return json.dumps(cfg,indent=2,ensure_ascii=False)+"\n"
def inject(lang):
    block=DISCLOSURE.replace('"',"'"); out=[]
    for line in lang.splitlines():
        m=re.match(r'^(\s*descript\s*=\s*")(.*)("\s*)$',line)
        if m and "Privacy policy:" not in m.group(2): line=m.group(1)+m.group(2)+block+m.group(3)
        else:
            m2=re.match(r"^(\s*descript\s*=\s*)(\S.*)$",line)
            if m2 and "Privacy policy:" not in m2.group(2): line=m2.group(1)+m2.group(2)+block
        out.append(line)
    return "\n".join(out)+("\n" if lang.endswith("\n") else "")
def render(platform):
    src=ROOT/"src"/KEY
    lang=inject((src/f"{KEY}.lang").read_text(encoding="utf-8")).replace("__PUBLISHER__",PUBLISHER)
    compose=(src/"docker-compose.yml").read_text(encoding="utf-8").replace("__APP_ID__",APP_ID)
    return {"config.ini":config_ini(platform),f"{APP_ID}.lang":lang,f"{APP_ID}.svg":(src/f"{KEY}.svg").read_bytes(),"docker-compose.yml":compose}
def main():
    for platform in ("x86_64","aarch64"):
        out=ROOT/"dist"/platform; out.mkdir(parents=True,exist_ok=True)
        p=out/f"{KEY}_{platform}.tar.gz"; files=render(platform)
        with open(p,"wb") as raw:
            with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0) as gz:
                with tarfile.open(fileobj=gz,mode="w") as tar:
                    for name in sorted(files):
                        data=files[name].encode() if isinstance(files[name],str) else files[name]
                        info=tarfile.TarInfo(name); info.size=len(data); info.mtime=0; info.uid=info.gid=0; info.uname=info.gname=""; info.mode=0o644
                        tar.addfile(info,io.BytesIO(data))
        print(p,hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=="__main__": main()
