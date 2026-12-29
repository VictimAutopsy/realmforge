"""Fetches the photographs of docs/hair.md into assets_src/refs/hair (never into the repository: they belong to those who took them) and writes credits.txt.
    python3 tools/characters/refs.py            all that are missing, slowly: the server answers 429 to anybody in a hurry
    python3 tools/characters/refs.py nape       one chapter"""
import hashlib, os, subprocess, sys, time, urllib.parse as U
TO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets_src', 'refs', 'hair')
# chapter: (name on Wikimedia Commons, by whom, licence, what it shows)
BOOK = {
    'nape': [('Nape.jpg', 'user אנדר-ויק', 'CC BY-SA 3.0', 'a soft, uneven edge a little under the ear lobe, down going on below'),
             ("Bald_Man's_Nape.jpg", 'Helpaeatcontu', 'CC BY-SA 3.0', 'shaved: where hair grows is plain to see'),
             ('Fumino_misedashi_eriashi.jpg', 'Joe Baz', 'CC BY 2.0', 'hair put up: it ends under the lobes, gets narrower and fades'),
             ("Young_woman's_neck.jpg", 'Jaci Berkopec', 'CC BY 2.0', 'the corner behind the ear, with loose fine hairs')],
    'tied': [('Maleponytail1.jpg', 'Rocky Mountain Goat', 'CC BY 3.0', 'curls tied low: streaks, a tail widest after a third'),
             ('Hair_tie.jpg', 'Eviatar Bach', 'CC0', 'straight ahead from behind: every hair on the shortest way to the cord, strays all round'),
             ("A_beginner's_ponytail_(DSCF0950).jpg", 'Trougnouf', 'CC BY 4.0', 'over and behind the ear; the sideburn stays short'),
             ('2009-10-27_pt_development_01.jpg', 'Dave Gates', 'CC BY 2.0', 'white hair: one sees each streak, and how flat it lies over the ear')],
    'beard': [('2012-11-13_21-14-21-barbe.jpg', 'ComputerHotline', 'CC BY 3.0', 'stubble: single hairs, each its own lean, black, red and white together'),
              ('Beard_close-up1020-3.jpg', 'Assianir', 'CC BY-SA 3.0', 'how flat they come out of the skin'),
              ('Beard_close-up1020-5.jpg', 'Assianir', 'CC BY-SA 3.0', 'the grey-blue shade where they go in')],
    'curls': [('Afro-textured_hair_close-up.jpg', 'Anna reg', 'CC BY-SA 3.0 at', 'tight curls: small rings that wind together'),
              ('Hairwaves_upclose.jpg', 'Roemelproduction', 'CC BY-SA 3.0', 'waves: neighbours in step, light on every crest')],
}
def get(name, to):
    h = hashlib.md5(name.encode()).hexdigest(); url = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{U.quote(name)}/500px-{U.quote(name)}'
    for t in range(4):
        r = subprocess.run(['curl', '-sL', '-m', '30', '-o', to + '.part', '-w', '%{http_code}', '-A', 'hair-reference-reader/1.0 (generic script)', url], capture_output=True, text=True).stdout
        if r == '200' and os.path.getsize(to + '.part') > 3000: os.replace(to + '.part', to); return True
        time.sleep(16)
    return False
if __name__ == '__main__':
    os.makedirs(TO, exist_ok=True); only = sys.argv[1:]
    for ch, L in BOOK.items():
        if only and ch not in only: continue
        for i, (name, *_) in enumerate(L):
            to = os.path.join(TO, f'{ch}_{i + 1}.jpg')
            if not os.path.exists(to): print(os.path.basename(to), 'there' if get(name, to) else 'did not come', flush=True); time.sleep(3)
    open(os.path.join(TO, 'credits.txt'), 'w').write(''.join(f'{ch}_{i + 1}.jpg  {t}. {by}, {lic}, https://commons.wikimedia.org/wiki/File:{U.quote(n)}\n' for ch, L in BOOK.items() for i, (n, by, lic, t) in enumerate(L)))
