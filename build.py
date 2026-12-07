"""Sestaví web ze src/verze.json, src/sablona.html a Markdownu každé verze (verze/<id>/<md>).

Nová verze:
  1. mkdir verze/vN a uložit tam upravený Markdown (název souboru je v poli "md")
  2. přidat záznam vN do src/verze.json (datum, název, změny, hlavička)
  3. python build.py
Starší verze se nemění, kořen webu vždy ukazuje poslední verzi.
"""
import hashlib
import json, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SABLONA = (ROOT / "src/sablona.html").read_text(encoding="utf-8")
VERZE = json.loads((ROOT / "src/verze.json").read_text(encoding="utf-8"))

# Odlet z Prahy pro odpocet v hlavicce a na strance Dnes (ISO 8601 vcetne posunu, CET = +01:00), 26. 11. v 10:20.
ODLET = "2026-11-26T10:20:00+01:00"
# Odlet domů (let EY 413 z Phuketu, thajský čas UTC+7). Po odletu z Prahy běží odpočet v hlavičce k tomuto okamžiku.
NAVRAT = "2026-12-19T21:00:00+07:00"

MD_VYCHOZI = "thajsko-phuket-bangkok.md"
SMER_VYCHOZI = ["Phuket", "Bangkok"]
LEDE_VYCHOZI = "Anežčin manuál s itinerářem otočeným pro přílet na Phuket a odlet z Bangkoku. Osnova, ne rozvrh: počty nocí jsou rozpětí, škrtat se dá."
MISTA_VYCHOZI = [
    ["Andaman", "Phuket Town"], [None, "Koh Yao Noi"], [None, "Krabi Town"], [None, "Khao Lak"],
    ["Prales", "Khao Sok, Cheow Lan"], [None, None], ["Záliv", "Prachuap, Kui Buri"],
    [None, "Sam Roi Yot"], [None, "Bangkok"],
]


# Odložené varianty (složka varianty/) se od 12. 11. 2026 ukazují na webu v záložce Varianty, v tomto pořadí (podle trasy).
# Soubor, který tu není, se přidá na konec podle abecedy.
VARIANTY_PORADI = ["prachuap.md", "vodopad-ngao.md", "raft-housy-cheow-lan.md", "khao-lak.md", "krabi.md", "krabi-dalsi-mista.md",
                   "phuket-town.md", "phuket-fun-friday-suvenyry.md"]


def varianty() -> list:
    soubory = sorted((ROOT / "varianty").glob("*.md"), key=lambda f: (
        VARIANTY_PORADI.index(f.name) if f.name in VARIANTY_PORADI else len(VARIANTY_PORADI), f.name))
    return [{"soubor": f.name, "md": f.read_text(encoding="utf-8")} for f in soubory]


def obsah_js(md: str) -> str:
    for bad in ("`", "${", "\\"):
        if bad in md:
            raise SystemExit(f"Markdown obsahuje {bad!r}, do JS šablony nejde vložit.")
    return "// Generováno z Markdownu verze skriptem build.py, needitovat ručně.\nwindow.THAJSKO_MD = `" + md + "`;\n"


def md_soubor(v: dict) -> str:
    return v.get("md", MD_VYCHOZI)


def stranka(v: dict, base: str) -> str:
    h = v["hlavicka"]
    facts = "\n".join(f"    <div><span>{k} </span><b>{x}</b></div>" for k, x in h["facts"])
    route = []
    for i, ((side, misto), noci) in enumerate(zip(h.get("mista", MISTA_VYCHOZI), h["route"]), start=1):
        misto = misto or h["faze6"]
        route.append(
            f'    <li><a href="#faze-{i}"><span class="side">{side or "&nbsp;"}</span>'
            f'<span class="dot">{i}</span><span class="pl">{misto}</span><span class="n">{noci}</span></a></li>'
        )
    cfg = {"id": v["id"], "base": base}
    if h.get("kam"):
        cfg["kam"] = h["kam"]  # sekce -> zalozka webu (pred, misto, ...): do v50 podle cisla sekce, od v51 podle nazvu
    cfg = json.dumps(cfg, ensure_ascii=False)
    a, z = v.get("smer", SMER_VYCHOZI)
    lede = v.get("lede", LEDE_VYCHOZI)
    sablona = SABLONA if lede else SABLONA.replace('  <p class="lede">{{LEDE}}</p>\n', "")
    return (sablona.replace("{{TITLE}}", f"Thajsko {a}–{z}").replace("{{H1}}", f'{a} <span class="arrow">→</span> {z}')
            .replace("{{LEDE}}", lede).replace("{{MD}}", md_soubor(v))
            .replace("{{EYEBROW}}", h["eyebrow"] + f' · verze {v["id"]} ({v["datum"]})').replace("{{FACTS}}", facts)
            .replace("{{ROUTE}}", "\n".join(route)).replace("{{CFG}}", cfg).replace("{{BASE}}", base).replace("{{ODLET}}", ODLET).replace("{{NAVRAT}}", NAVRAT).replace("{{BUST}}", bust(v)))


def bust(v):
    """Krátký otisk obsahu: připojuje se za názvy skriptů, aby prohlížeč po nové verzi nenačetl starý obsah z mezipaměti."""
    md = (ROOT / "verze" / v["id"] / md_soubor(v)).read_text(encoding="utf-8")
    return hashlib.sha1((json.dumps(VERZE, ensure_ascii=False) + md + json.dumps(varianty(), ensure_ascii=False)).encode("utf-8")).hexdigest()[:8]


def zkontroluj_kam(v: dict, md: str) -> None:
    """Od v51 jsou sekce bez čísel a hlavicka.kam je klíčované názvem sekce (část nadpisu ## před dvojtečkou nebo závorkou,
    u sekcí se společným začátkem celý nadpis bez závorky).
    Název, který v kam chybí, by web tiše zařadil do záložky Na místě, proto build v takovém případě spadne."""
    kam = v["hlavicka"].get("kam")
    if not kam or any(k.isdigit() for k in kam):
        return  # starší verze: klíčem je číslo sekce z nadpisu
    nadpisy = []
    for blok in re.split(r"(?m)^(?=## )", md):
        if not blok.startswith("## ") or re.search(r"(?m)^### Fáze \d+:", blok):
            continue  # úvod souboru a itinerář (pozná se podle nadpisů fází) do kam nepatří
        nadpisy.append(blok.split("\n", 1)[0][3:].strip())
    # stejný začátek před dvojtečkou (Místa na trase: Bangkok, Místa na trase: Krabi) = názvem je celý nadpis bez závorky
    zacatky = [re.split(r"[:(]", n)[0].strip() for n in nadpisy]
    nazvy = [n.split("(")[0].strip() if zacatky.count(z) > 1 else z for n, z in zip(nadpisy, zacatky)]
    chybi = [n for n in nazvy if n not in kam]
    navic = [k for k in kam if k not in nazvy]
    if chybi or navic:
        raise SystemExit(f"{v['id']}: hlavicka.kam nesedí na nadpisy sekcí. Chybí v kam: {chybi}. Nemá nadpis: {navic}.")


def souradnice_fazi(md: str):
    """Sloupec "Střed na mapě" v tabulce na úvodu sekce Itinerář po fázích: {číslo fáze: (lat, lon) nebo None}.
    Vrací None, když sekce nebo sloupec chybí (verze do v52 přehledovou mapu nemají)."""
    m = re.search(r"(?m)^## Itinerář po fázích\s*$", md)
    if not m:
        return None
    uvod = re.split(r"(?m)^### ", md[m.end():], maxsplit=1)[0]
    radky = [r for r in uvod.split("\n") if r.startswith("|")]
    if not radky:
        return None
    hlavicka = [c.strip() for c in radky[0].strip().strip("|").split("|")]
    if "Střed na mapě" not in hlavicka:
        return None
    ix = hlavicka.index("Střed na mapě")
    out = {}
    for r in radky[2:]:
        bunky = [c.strip() for c in r.strip().strip("|").split("|")]
        if len(bunky) <= ix or not bunky[0].isdigit():
            continue  # řádek Celkem
        s = re.search(r"(\d{1,2}\.\d+),\s*(\d{2,3}\.\d+)", bunky[ix])
        out[int(bunky[0])] = (float(s.group(1)), float(s.group(2))) if s else None
    return out


def zkontroluj_mapu(v: dict, md: str, povinna: bool) -> None:
    """Přehledová mapa bere středy fází z Markdownu. Poslední verze musí mít souřadnici u každé fáze, jinak by mapa
    tiše chyběla nebo by některý kroužek nestál nikde. Starší verze sloupec mít nemusí, ale když ho mají, musí sedět."""
    body = souradnice_fazi(md)
    if body is None:
        if povinna:
            raise SystemExit(f"{v['id']}: v tabulce na úvodu Itinerář po fázích chybí sloupec Střed na mapě, přehledová mapa by se nezobrazila.")
        return
    fazi = len(re.findall(r"(?m)^### Fáze \d+:", md))
    chybi = [i for i in range(1, fazi + 1) if body.get(i) is None]
    navic = [i for i in body if i < 1 or i > fazi]
    mimo = [i for i, b in body.items() if b and not (5.0 <= b[0] <= 21.0 and 97.0 <= b[1] <= 106.0)]
    if chybi or navic or mimo:
        raise SystemExit(f"{v['id']}: sloupec Střed na mapě nesedí na fáze. Bez souřadnice: {chybi}. Fáze navíc: {navic}. Mimo Thajsko: {mimo}.")


TYPY_BODU = {"must see", "volitelně", "ubytování", "doprava"}


def zkontroluj_mapy_fazi(v: dict, md: str) -> None:
    """Mapa fáze (od v56) se kreslí z tabulky v bloku Mapy dané fáze (sloupce Místo, Typ, Souřadnice, Odkaz do Map).
    Fáze bez takové tabulky mapu nemá. Když ji má, musí mít každý řádek známý typ, souřadnici v Thajsku a odkaz do Google Maps,
    jinak by bod na webu tiše chyběl."""
    for blok in re.split(r"(?m)^### ", md)[1:]:
        m = re.match(r"Fáze (\d+):", blok)
        if not m:
            continue
        blok = re.split(r"(?m)^## ", blok, maxsplit=1)[0]  # fáze končí u dalšího nadpisu ##, jinak by poslední fáze přibrala tabulky z dalších sekcí
        radky = [r for r in blok.split("\n") if r.startswith("|")]
        tabulky, akt = [], []
        for r in radky + [""]:
            if r:
                akt.append(r)
            elif akt:
                tabulky.append(akt)
                akt = []
        for t in tabulky:
            hl = [c.strip() for c in t[0].strip().strip("|").split("|")]
            if not all(k in hl for k in ("Místo", "Typ", "Souřadnice")):
                continue
            iM, iT, iS = hl.index("Místo"), hl.index("Typ"), hl.index("Souřadnice")
            iO = hl.index("Odkaz do Map") if "Odkaz do Map" in hl else None
            chyby = []
            for r in t[2:]:
                b = [c.strip() for c in r.strip().strip("|").split("|")]
                if len(b) < len(hl):
                    chyby.append(f"{r[:40]}: chybí sloupce")
                    continue
                s = re.search(r"(\d{1,2}\.\d+),\s*(\d{2,3}\.\d+)", b[iS])
                if not b[iM]:
                    chyby.append(f"{r[:40]}: prázdné místo")
                if b[iT].lower() not in TYPY_BODU:
                    chyby.append(f"{b[iM]}: neznámý typ {b[iT]!r}")
                if not s or not (5.0 <= float(s.group(1)) <= 21.0 and 97.0 <= float(s.group(2)) <= 106.0):
                    chyby.append(f"{b[iM]}: souřadnice chybí nebo jsou mimo Thajsko")
                if iO is not None and "https://www.google.com/maps/" not in b[iO]:
                    chyby.append(f"{b[iM]}: chybí odkaz do Google Maps")
            if len(t) < 4:
                chyby.append("tabulka má méně než dva body")
            if chyby:
                raise SystemExit(f"{v['id']}: mapa fáze {m.group(1)} nesedí: " + "; ".join(chyby))


TABY = ["Před cestou", "Itinerář", "Ubytování, termíny", "Ubytování: termíny", "Ubytování", "Zajímavosti", "Na místě", "Revolut", "Verze"]  # musí sedět na SEKCE v src/sablona.html


def _bez_zavorky(t: str) -> str:
    return re.sub(r"\s*\([^)]*\)\s*$", "", t).strip()


def _shoda(text: str, aliasy) -> bool:
    """Začíná text některým z aliasů a za ním nepokračuje písmeno? (stejné pravidlo jako ve funkci shoda v šabloně)"""
    return any(text.startswith(a) and not re.match(r"[A-Za-zÀ-ž0-9]", text[len(a):len(a) + 1]) for a in aliasy)


def zkontroluj_odkazy(v: dict, md: str) -> None:
    """Odkazy v textu (od v59) vyrábí web sám z frází jako "sekce Etiketa", "v záložce Itinerář", "fáze 5" a "viz Přesun dál", cíle bere z nadpisů verze.
    Fráze, ke které se cíl nenajde, zůstane obyčejným textem. Tady se u poslední verze jen vypíše upozornění (build nepadá), ať se překlep nebo
    zbytek starého číslování ("sekce Doprava a 5") opraví, než ho někdo hledá na webu. Pravidla musí sedět na funkci najdiOdkazy v src/sablona.html."""
    sekce, fazi, bloky, faze_bloky, akt = {}, 0, {}, {}, None
    for blok in re.split(r"(?m)^(?=## )", md):
        if not blok.startswith("## "):
            continue
        t = re.sub(r"^\d+\.\s*", "", blok.split("\n", 1)[0][3:].strip())
        if re.search(r"(?m)^### Fáze \d+:", blok):
            sekce["Itinerář po fázích"] = t
            continue
        n = _bez_zavorky(t)
        for a in {n, _bez_zavorky(re.split(r"[:(]", t)[0]), n.split(",")[0].strip()}:
            if len(a) >= 4:
                sekce[a] = t if sekce.get(a, t) == t else None  # stejné jméno u dvou sekcí = nejednoznačné
    sekce = [a for a, t in sekce.items() if t]
    for blok in re.split(r"(?m)^### ", md)[1:]:
        m = re.match(r"Fáze (\d+):", blok)
        if m:
            fazi = max(fazi, int(m.group(1)))
            al = set()
            for h in re.findall(r"(?m)^#### (.+)$", blok):
                n = _bez_zavorky(h.strip())
                pred = n.split(":")[0].strip()
                bez = pred.split(" a ")[0].strip()
                al |= {x for x in (n, pred, bez if len(bez.split()) >= 2 else "") if len(x) >= 4}
            faze_bloky[int(m.group(1))] = al
    upoz, faze_ted = [], None
    for radek in md.split("\n"):
        mf = re.match(r"### Fáze (\d+):", radek)
        if mf:
            faze_ted = int(mf.group(1))
        elif radek.startswith("## "):
            faze_ted = None
        if radek.startswith("#"):
            continue
        for m in re.finditer(r"(^|[^A-Za-zÀ-ž])(sekc(?:e|i|í|ích)|záložk(?:a|u|y|ou)|záložce|blok(?:u)?|viz)(?=\s)", radek):
            kdy, zbytek = m.group(2), radek[m.end():].lstrip()  # mezera za spouštěcím slovem se nespotřebuje, ať může být předponou dalšího ("viz sekce X")
            if kdy.startswith("sekc"):
                nalezeno = next((a for a in sorted(sekce, key=len, reverse=True) if _shoda(zbytek, [a])), None)
                if nalezeno and re.match(r"\s+a\s+\d", zbytek[len(nalezeno):]):
                    upoz.append(f"zbytek starého číslování: {kdy} {zbytek[:len(nalezeno) + 8]!r}")
                elif not nalezeno and re.match(r"[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ0-9]", zbytek):
                    upoz.append(f"sekce, která neexistuje: {kdy} {zbytek[:40]!r}")
            elif kdy.startswith("zál"):
                if not _shoda(zbytek, TABY) and re.match(r"[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ0-9]", zbytek):
                    upoz.append(f"záložka, která neexistuje: {kdy} {zbytek[:40]!r}")
            elif kdy != "viz" and re.match(r"[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ0-9]", zbytek):
                if not (faze_ted and _shoda(zbytek, faze_bloky.get(faze_ted, ()))):
                    upoz.append(f"blok, který ve fázi neexistuje: {kdy} {zbytek[:40]!r}")
        for m in re.finditer(r"(^|[^A-Za-zÀ-ž])[Ff]áz(?:e|i|í|ích|ím|emi)\s+(\d{1,2})((?:\s*(?:až|a)\s*\d{1,2}(?![\d]|\.\s*\d))*)(?![\d]|\.\s*\d)", radek):
            for c in [m.group(2)] + re.findall(r"\d{1,2}", m.group(3)):
                if not 1 <= int(c) <= fazi:
                    upoz.append(f"fáze, která neexistuje: {m.group(0).strip()!r}")
                    break
    for u in dict.fromkeys(upoz):
        print(f"Pozor ({v['id']}), odkaz v textu: {u}")


SW_STALE = ["fonts/hanken-grotesk-latin-wght-normal.woff2", "fonts/hanken-grotesk-latin-ext-wght-normal.woff2",
            "fonts/hanken-grotesk-latin-wght-italic.woff2", "fonts/hanken-grotesk-latin-ext-wght-italic.woff2",
            "fonts/ibm-plex-mono-latin-400-normal.woff2", "fonts/ibm-plex-mono-latin-ext-400-normal.woff2",
            "fonts/ibm-plex-mono-latin-500-normal.woff2", "fonts/ibm-plex-mono-latin-ext-500-normal.woff2",
            "vendor/marked.min.js", "vendor/leaflet/leaflet.js", "vendor/leaflet/leaflet.css",
            "manifest.webmanifest", "ikona-192.png", "ikona-180.png"]


def zapis_sw(posledni: dict) -> None:
    """Offline režim (od 12. 11. 2026): sw.js ze šablony src/sw.js. Při první návštěvě se uloží aktuální verze webu
    (stránka, obsah, fonty, Leaflet). VERZE je otisk všech těch souborů, takže každá změna obsahu nebo šablony
    znamená nový service worker a telefon si při příští návštěvě s připojením stáhne novou kopii."""
    b = bust(posledni)
    soubory = ["./", f"verze.js?v={b}", f"varianty.js?v={b}", f"thajsko-obsah.js?v={b}"] + SW_STALE
    h = hashlib.sha1()
    for s in ["index.html", "verze.js", "varianty.js", "thajsko-obsah.js"] + SW_STALE + ["src/sw.js"]:
        h.update((ROOT / s).read_bytes())
    sw = (ROOT / "src/sw.js").read_text(encoding="utf-8")
    sw = sw.replace("{{VERZE}}", h.hexdigest()[:10]).replace("{{SOUBORY}}", json.dumps(soubory, ensure_ascii=False))
    (ROOT / "sw.js").write_text("// Generováno skriptem build.py ze src/sw.js, needitovat ručně.\n" + sw, encoding="utf-8")


def main():
    verejne =[{**{k: v.get(k) for k in ("id", "datum", "nazev", "zmeny", "commit")}, "md": md_soubor(v)} for v in VERZE]
    (ROOT / "verze.js").write_text(
        "// Generováno skriptem build.py ze src/verze.json.\nwindow.THAJSKO_VERZE = "
        + json.dumps(verejne, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")

    (ROOT / "varianty.js").write_text(
        "// Generováno skriptem build.py ze složky varianty/, needitovat ručně.\nwindow.THAJSKO_VARIANTY = "
        + json.dumps(varianty(), ensure_ascii=False) + ";\n", encoding="utf-8")

    for v in VERZE:
        d = ROOT / "verze" / v["id"]
        md = (d / md_soubor(v)).read_text(encoding="utf-8")
        zkontroluj_kam(v, md)
        zkontroluj_mapu(v, md, v is VERZE[-1])
        zkontroluj_mapy_fazi(v, md)
        if v is VERZE[-1]:
            zkontroluj_odkazy(v, md)
        (d / "thajsko-obsah.js").write_text(obsah_js(md), encoding="utf-8")
        (d / "index.html").write_text(stranka(v, "../../"), encoding="utf-8")

    posledni = VERZE[-1]
    d = ROOT / "verze" / posledni["id"]
    for stary in {md_soubor(x) for x in VERZE} - {md_soubor(posledni)}:
        (ROOT / stary).unlink(missing_ok=True)
    shutil.copyfile(d / md_soubor(posledni), ROOT / md_soubor(posledni))
    shutil.copyfile(d / "thajsko-obsah.js", ROOT / "thajsko-obsah.js")
    (ROOT / "index.html").write_text(stranka(posledni, "./"), encoding="utf-8")
    zapis_sw(posledni)

    a, z = posledni.get("smer", SMER_VYCHOZI)
    radky = ["# Změnový list", "", f"Itinerář Thajsko, aktuálně směr {a} → {z}. Nejnovější verze nahoře.", ""]
    for i in range(len(VERZE) - 1, -1, -1):
        v = VERZE[i]
        radky += [f"## {v['id']}: {v['nazev']} ({v['datum']})", ""]
        odkazy = [f"[web](https://polachp.github.io/dovolena-thajsko-2026/verze/{v['id']}/)",
                  f"[Markdown](verze/{v['id']}/{md_soubor(v)})"]
        if i > 0 and v.get("commit") and VERZE[i-1].get("commit"):
            odkazy.append(f"[rozdíl proti {VERZE[i-1]['id']}](https://github.com/polachp/dovolena-thajsko-2026/compare/{VERZE[i-1]['commit']}...{v['commit']})")
        radky += [" · ".join(odkazy), ""] + [f"- {z}" for z in v["zmeny"]] + [""]
    (ROOT / "ZMENY.md").write_text("\n".join(radky), encoding="utf-8")
    print("Hotovo:", ", ".join(v["id"] for v in VERZE), "| aktuální:", posledni["id"])


if __name__ == "__main__":
    main()
