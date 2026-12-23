# Dovolená Thajsko 2026

Itinerář jižního Thajska podle manuálu od Anežky. Aktuální verze: směr Bangkok → Phuket, 26. 11.–19. 12. 2026.

- Web (aktuální verze): https://polachp.github.io/dovolena-thajsko-2026/
- Deník z cesty: https://polachp.github.io/dovolena-thajsko-2026/denik/ (složka `denik/`, samostatná stránka, build ji nemění)
- Starší verze: `verze/<id>/` (web i Markdown), přehled v [ZMENY.md](ZMENY.md)

## Pravidlo číslo jedna: Markdown je zdroj, web se generuje

Jediný soubor, který se edituje ručně, je Markdown poslední verze:

```
verze/v119/thajsko-bangkok-phuket.md
```

Poslední verze je poslední záznam v `src/verze.json`, název jejího Markdownu je v poli `md`.

Z tohoto Markdownu se generuje všechno ostatní. Po každé změně textu se musí znovu spustit `python build.py`, jinak web ukazuje starý obsah.

Generované soubory, do kterých se nikdy nepíše ručně (build je přepíše):

- `index.html` a `verze/*/index.html`
- `thajsko-obsah.js` a `verze/*/thajsko-obsah.js`
- `verze.js`
- `ZMENY.md`
- `thajsko-bangkok-phuket.md` v kořeni repa (kopie Markdownu poslední verze, dělá ji `build.py` kvůli odkazu z webu)

Editace kořenového `thajsko-bangkok-phuket.md` je typická chyba: soubor vypadá jako hlavní zdroj, ale je to kopie a příští build ji přepíše. Totéž platí pro editaci přes webové rozhraní GitHubu.

Starší verze (`verze/v1` až `verze/v117`) se neupravují, slouží jako archiv. Číslo poslední verze se v tomto souboru i v `CLAUDE.md` přepisuje s každou novou verzí.

## Struktura

- `verze/vN/<md>`: zdrojový text verze N, jediné místo, kde se text edituje
- `src/verze.json`: seznam verzí, změnový list a údaje do hlavičky webu
- `src/sablona.html`: šablona stránky (od 12. 11. 2026 vzhled Kapesní průvodce s paletou Nefrit, světlý i tmavý režim, navigace Dnes, Trasa, Průvodce, Více; popis v `CLAUDE.md`)
- `src/sw.js`: šablona service workeru pro offline režim, `build.py` z ní dělá `sw.js` v kořeni (needitovat)
- `fonts/`, `vendor/`: písma a knihovny (Leaflet, marked) uložené v repu, aby web fungoval offline
- `manifest.webmanifest`, `ikona-*.png`: přidání webu na plochu telefonu
- `build.py`: vygeneruje `index.html`, `verze/*/index.html`, `thajsko-obsah.js`, `verze.js`, `ZMENY.md`, `sw.js` a kopii Markdownu v kořeni
- `varianty/`: vyřazené části itineráře uložené jako záložní varianty (na webu v záložce Varianty), například [Khao Lak](varianty/khao-lak.md), [celá zastávka v Krabi](varianty/krabi.md), [další místa v Krabi](varianty/krabi-dalsi-mista.md), [Phuket Town jako poslední noc](varianty/phuket-town.md), [Fun Friday a suvenýry na Phuketu](varianty/phuket-fun-friday-suvenyry.md), [vodopád Ngao u Ranongu](varianty/vodopad-ngao.md) a [raft housy na jezeře Cheow Lan](varianty/raft-housy-cheow-lan.md)
- `CLAUDE.md`: postup pro práci s repem v Claude session

## Jak udělat změnu v itineráři

Drobná oprava i velký zásah se řeší stejně: vznikne nová verze. Stará zůstane dostupná na webu i v repu.

1. Zkopírovat `verze/vN/` do `verze/vN+1/` (stačí Markdown, zbytek dogeneruje build).
2. Upravit Markdown ve `verze/vN+1/`.
3. Přidat záznam `vN+1` do `src/verze.json`: `id`, `datum`, `nazev`, `md`, `smer`, `lede`, `zmeny`, `hlavicka`. Přepsat číslo poslední verze a stav rozpracovaného v `README.md` a `CLAUDE.md`.
4. Commit textu verze. Hash tohoto commitu zapsat do pole `commit` u nové verze v `src/verze.json` (slouží pro odkaz na rozdíl proti předchozí verzi).
5. `python build.py`, commit, push.

Build vypíše seznam verzí a která je aktuální. Po pushi se web na GitHub Pages obnoví do pár desítek sekund.

### Omezení build skriptu

Markdown nesmí obsahovat zpětný apostrof, `${` ani zpětné lomítko. Vkládá se do JS template literálu a build v takovém případě skončí chybou.

## Co je v itineráři rozpracované

Od v53 má úvod záložky Itinerář přehledovou mapu: kroužky fází berou souřadnice z Markdownu (sloupec Střed na mapě v tabulce na úvodu Itinerář po fázích, pravidla v `CLAUDE.md`). Od v56 má mapu s body stránka fáze 1 (Bangkok), od v58 i stránky fází 2 až 4 a od v62 i fází 5 až 8: body a jejich barvy (must see, volitelně, ubytování a doprava) se berou z tabulky v bloku Mapy dané fáze. Podklad je CARTO Voyager s popisky latinkou, bezplatný klíč je v konstantě `CARTO_KLIC` v `src/sablona.html`. Od v59 jsou fráze v textu jako „v sekci Etiketa“ nebo „fáze 5“ klikací odkazy (pravidla v `CLAUDE.md`), od v60 jsou kroužky na přehledové mapě poloprůhledné a mapy fází se otevřou zdálky.

Stav k v119: Khao Sok má 5 nocí (10.–15. 12.), Koh Yao Noi 3 (15.–18. 12., Kanitta Homestay posunutý o den), noc 14.–15. 12. je volná a rozhodne se podle Khao Sok. Stav k v118: 6 fází, 22 nocí. Od v118 má Koh Phayam 5 nocí (5.–10. 12.), Khao Sok je 10.–14. 12. (noc 11.–12. 12. na jezeře beze změny), Krabi je vyřazené (`varianty/krabi.md`) a 14. 12. se jede z Khao Sok rovnou na Koh Yao Noi, které je teď fáze 5, Nai Yang fáze 6. Ubytování ve vesnici Khao Sok na 10.–11. a 12.–14. 12. zatím není zarezervované (Bingo Hostel zrušený), Vacation House v Krabi se ruší. Následující věty popisují starší verze s tehdejšími čísly fází. Od v117 je na Koh Yao Noi zarezervovaný Kanitta Homestay u Tha Khao (Pyramid Bungalow a Tabeak View Point zrušené). Od v116 je v Khao Sok jen Bingo Hostel (Little wild house zrušený). Od v115 mají body seznamu co uvidíte u fází odkazy do Google Maps. Od v114 má fáze 3 volitelný výlet lodí na šnorchlování na okolní ostrovy. Od v113 je předodletový checklist celý hotový (cestovní pojištění sjednané) a kalkulačka Revolutu počítá jen s výběry a převodem na bahty. Od v112 má web ve skupině Více záložku Revolut s kalkulačkou poplatků za výběry a platby kartou podle tarifu. Od v106 je auto v Hua Hin na 30. 11. až 4. 12. zarezervované u Thai Rent A Car (pobočka Hua Hin Downtown, připojištění PLDW se kupuje na pobočce). Od v102 je ve fázi 2 minivan z Chumphonu do Ranongu (stanoviště na Poraminmankha Road, každé dvě hodiny 7:00–17:00, lístek na místě). Od v101 je ve fázi 4 minivan Smiley z mola do Ao Nang 12. 12. v 15:00 (lístek u Smiley v den odbavení, velká zavazadla s sebou na molo). Do Hua Hin 30. 11. je koupená dodávka Vivatrip (9:00 od Khao San, příjezd 12:10), vlak už byl plný. Vlak 4. 12. z Hua Hin do Chumphonu (10:36, příjezd 13:50) je koupený. Ve v82 se zrušila fáze 3 Prachuap (obsah ve `varianty/prachuap.md`), Sam Roi Yot má 4 noci (30. 11.–4. 12.) a Prachuap je ve fázi 2 jako volitelný výlet autem, fáze od Ranongu mají o jedno číslo méně. Zbytek odstavce je stav k v66 a čísla fází v něm jsou podle tehdejšího číslování, aktuální přehled nedořešeného je v `CLAUDE.md` v oddílu Co je rozpracované. Stav k v66: 8 fází, 22 nocí, přepočet nocí je hotový (Khao Lak vyřazený). Itinerář má jednotnou stavbu fází: krátký popis, co uvidíte, podrobnosti jako nadpisy 4. úrovně, které web zobrazí sbalené (pravidla v `CLAUDE.md`). Khao Sok má 4 noci (8.–12. 12.), Krabi 2 (12.–14. 12.) a Koh Yao Noi 4 (14.–18. 12.). Nedořešená je noc na jezeře Cheow Lan (přespání je rozhodnuté, rezervovat před odletem, do 25. 11., zbývá zjistit cenu a kde balíček koupit), ověření programu na Koh Yao Noi (kajak na Koh Nok, loď na Koh Hong, skútr a rybářské vesnice na západě jsou dohodnuté, ale neověřené) a rezervace ubytování ve fázích 5 až 8, která je až na noci 10.–12. 12. v Khao Sok (jedna na jezeře, druhá ve vesnici) hotová (na Phuketu je rezervovaný Wattana Bungalow v Nai Yang, 18.–19. 12., přes Booking.com, zrušit zdarma do 16. 12.; v Khao Sok jsou rezervované Bingo Hostel Khao Sok, 8.–10. 12., a Flora Hostel KhaoSok, 8.–9. 12., oba přes Booking.com; noc 8.–9. 12. je zarezervovaná dvakrát a jedno z ubytování je potřeba zrušit; v Krabi je potvrzený Vacation House, 12.–14. 12., přes Booking.com; na Koh Yao Noi jsou na noci 14.–18. 12. zarezervované Pyramid Bungalow, s klimatizací, zrušit zdarma do 6. 12., a Tabeak View Point, bez klimatizace, zrušit zdarma do 14. 12., obě přes Booking.com, jedno je potřeba zrušit; fáze 1 až 4 jsou rezervované přes Agodu, termíny zrušení zdarma jsou u fází a seřazené v tabulce v záložce Ubytování, termíny). Loď z Koh Yao Noi na Phuket (18. 12., mola Manoh a Laem Sai, obě na Bang Rong, lístek 2 až 3 dny předem) je zapsaná ve fázi 7, časy a ceny jsou neověřené. Ve fázi 5 je volitelné sloní útočiště Khao Sok Elephant Sanctuary (program a cena se ověřují). Fáze 8 je nabídka možností v Nai Yang (trh jako povinný bod, letadla a procházky po plážích, sloní lávka Observe, Nai Thon), cena a hodiny jsou neověřené, odlet je v sobotu 19. 12. ve 21:00. Ve fázi 1 je blok Doprava po Bangkoku (metro, Airport Rail Link, lodě, Grab), je podle zdrojů z listopadu 2026 a na místě se ověřuje, jestli karta v metru projde. Mapy fází 1 až 8 jsou hotové, část souřadnic je přibližná (ve fázi 1 ubytování a sraz na plavbu po klongech jen orientačně, ve fázi 4 poloha mangrovů jen podle popisu, ve fázi 5 jezero a molo Ratchaprapha, ve fázi 7 molo Manoh a ostrov Koh Nok, které se ověřují na místě). Před odletem zbývá koupit jízdenku na vlak č. 43 na 30. 11. (Bangkok → Hua Hin) a zamluvit auto v Hua Hin na 30. 11. až 3. 12., sjednat cestovní pojištění nejpozději den před odletem (před koupí zkontrolovat, jestli kryje čtyřkolky a skútry). Jízdenky na vlak na 3. a 4. 12. jdou nejspíš koupit až den předem (neověřeno, v D-Ticket nebo 12Go). Podrobnosti v sekci Co se ještě dořeší v Markdownu.
