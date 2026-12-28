#!/usr/bin/env python3
"""Analyse des avis publics uniquement, dans GitHub Actions. Aucune cle dans le site."""
import json, os, urllib.request, urllib.error, time
from pathlib import Path

MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
KEY = os.getenv('GEMINI_API_KEY', '')
LIMIT = 5

def main():
    avis = json.loads(Path('collecte.json').read_text(encoding='utf-8'))
    analyses = {}
    if not KEY:
        print('Gemini non configure; aucune analyse IA.')
    else:
        for a in avis[:LIMIT]:
            url = str(a.get('url', ''))
            if not url or not str(a.get('obj', '')).strip(): continue
            prompt = ('Tu es analyste des marches publics du Senegal pour SIDNA, specialisee en archivage, '
                      'numerisation, GED, documentation et bibliotheques. Analyse UNIQUEMENT les informations '
                      'de cet avis, sans inventer les exigences. Reponds en francais, 120 mots maximum, '
                      'avec 3 sections : Resume, Points a verifier dans le DAO, Avis provisoire GO/A ANALYSER/NO GO. '
                      'Mentionne clairement les informations manquantes. Ne presente pas ton avis comme une decision.\n'
                      + json.dumps({k:a.get(k,'') for k in ('obj','org','cat','deadline','procedure','ref','lieu')},ensure_ascii=False))
            payload = json.dumps({'contents':[{'parts':[{'text':prompt}]}],
                                  'generationConfig':{'maxOutputTokens':350,'temperature':0.2}}).encode()
            req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/' + MODEL + ':generateContent',
                    data=payload, headers={'Content-Type':'application/json','x-goog-api-key':KEY},method='POST')
            try:
                with urllib.request.urlopen(req,timeout=35) as response: result=json.load(response)
                text=''.join(part.get('text','') for part in result.get('candidates',[{}])[0].get('content',{}).get('parts',[]))
                if text.strip(): analyses[url]={'texte':text.strip(),'modele':MODEL}
            except (urllib.error.HTTPError,urllib.error.URLError,TimeoutError,ValueError,IndexError) as exc:
                print('Analyse indisponible pour un avis :',type(exc).__name__)
            time.sleep(1)
    Path('analyses.json').write_text(json.dumps(analyses,ensure_ascii=False,indent=2),encoding='utf-8')
    print(len(analyses),'analyse(s) IA generee(s),',len(avis),'avis disponibles')
if __name__=='__main__':main()
