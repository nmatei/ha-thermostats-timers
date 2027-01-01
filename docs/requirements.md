# Requirements

- Home Assistant
- Calendar integration
- Climate integration

## Momentan folosesc

- Calendarul Google prin integrarea Calendar din Home Assistant
- Termostate de la Salus
- Aparate de aer conditionat de la Midea Smart AC
- Aparate de aer conditionat de la Daikin

## Cerințe

### Descrierea problemei

Momentan folosesc mai multe automatizari pentru a controla termostatele și aparatele de aer condiționat în funcție de evenimentele din calendar, dar și automatizări pentru timere care imi permit să rulez acțiuni la intervale de timp prestabilite.

Problema este că gestionarea acestor automatizări devine complexă pe măsură ce numărul de dispozitive și evenimente din calendar crește, iar sincronizarea între calendar și timere devine dificil de menținut. De asemenea un restart de home assistant poate duce la pierderea stării curente a timere-lor și la necesitatea de a reinițializa manual anumite automatizări sau unele termostate rămân in starea de manual control dacă se face un restart al sistemului în timp ce acestea sunt active.

### Cerințe de implementare

#### Dispozitive și configurare

Vreau o soluție care la configurare pot adăuga mai multe termostate (sau toate termostatele disponibile) și aparate de aer condiționat, să pot defini pentru fiecare o termperatură țintă și un program de funcționare bazat pe evenimentele din calendar și timere. De asemenea, soluția trebuie să gestioneze corect starea dispozitivelor după un restart al Home Assistant, fără a necesita reinițializarea manuală a automatizărilor sau a dispozitivelor.

Soluția vreau să deseneze un type: custom card, care poate fi adăugat pe orice dashboard, aceasta trebuie să afiseze entitatea fiecărui termostat și aparat de aer condiționat configurat, împreună cu starea curentă, și apoi posibilitatea de a rula un timer pentru fiecare dispozitiv în parte, să pot alege pe cat timp vreau să ruleze timer-ul, apoi aceasta va schimba starea termostatului la temperatura si programul dorit, la final sa revina la starea initiala.

Dacă un timer e deja running vreau in dreapta termostatului să văd timpul rămas până la finalizarea acestuia. să pot da cancel cu un confirm înainte (să nu dau din greșala x - cancel).

De asemenea, soluția trebuie să permită configurarea ușoară a temperaturii țintă și a programului de funcționare pentru fiecare dispozitiv, să gestioneze corect starea dispozitivelor după un restart al Home Assistant și să ofere feedback vizual în card despre starea curentă a timer-ului și a dispozitivului.

#### Calendar

Vreau ca soluția să permită integrarea cu calendarul pentru a prelua evenimentele și a ajusta automat temperatura și programul de funcționare al dispozitivelor în funcție de acestea. De asemenea, trebuie să fie posibilă configurarea regulilor care definesc cum evenimentele din calendar influențează starea dispozitivelor, inclusiv prioritizarea între evenimente și timere. Pentru fiecare dispozitiv sa pot defini daca vreau sa auto porneasca pentru evenimentele din calendar, la ce temperatură să fie setat, cu cît timp înainte de evenimentul din calendar trebuie să se activeze (am mai multe timpuri de termostate care vor activa încalzirea în pardoseală (necesită mai mult timp), unele vor activa încălzirea prin calorifere, altele prin aer condiționat), și să pot dezactiva această funcționalitate dacă doresc.
Soluția trebuie să gestioneze evenimentele din calendar și timerele la fel ca automatizările de până acum. De asemenea, soluția trebuie să fie flexibilă pentru a permite adăugarea de noi reguli și ajustarea comportamentului dispozitivelor fără a modifica manual automatizările existente.

### Precizări (2026-12-06)

- Cardul afișează duratele ca cercuri (ca în `ha-ev-charging-dynamic-power`): 30 min, 1 h, 2 h, 3 h, 4 h.
- La finalul unui timer sau eveniment, fiecare dispozitiv rulează o acțiune de final aleasă la configurare: revine la un preset (ex. Salus → „Follow Schedule”) sau se oprește (ex. AC).
- Când un timer și un eveniment din calendar se suprapun, dispozitivul rămâne activ cât există cel puțin unul; revine doar când s-a terminat și ultimul.
- Acțiunile suplimentare la evenimente (ex. viteza ventilatoarelor la Sanctuar) rămân automatizări separate, nu fac parte din integrare.
- Pornirea automată din calendar are luni active per dispozitiv (ex. octombrie–aprilie pentru încălzire). Timerele manuale merg oricând.

### Card compact (2026-12-06)

- Timpul rămas se afișează pe același rând cu numele termostatului, în partea dreaptă.
- Cercurile cu duratele sunt ascunse; apar doar când apăs un buton de pornire timer, aflat tot pe primul rând.
- Butonul de pornire este tot un cerc: conturul albastru arată 1 h cât nu rulează niciun timer, iar cât un timer e activ arată durata timer-ului pornit.

### Setări pe pagina dispozitivului, copiere, icon (2026-12-07)

- Pe pagina dispozitivului vreau să văd și să pot schimba rapid, pe lângă temperatura de confort: cuvintele cheie din calendar, cu cât timp înainte de eveniment pornește și lunile cu pornire din calendar.
- Lunile se scriu ca text, cu intervale: „10-4” (octombrie–aprilie), „10-4, 6”; gol înseamnă tot anul.
- La adăugarea unui dispozitiv pot copia setările unui dispozitiv existent, apoi schimb termostatul și ce mai diferă.
- Pot alege un icon pentru fiecare dispozitiv (ex. `mdi:bee`), care apare pe card în locul celui implicit. Icon-ul se vede și se poate schimba și pe pagina dispozitivului.
- În configurarea cardului pot reordona dispozitivele cu drag & drop.

### Evenimentul în dreapta, ca timer-ul (2026-12-07)

- Evenimentul din calendar se afișează în partea dreaptă a dispozitivului, ca timer-ul, nu pe un rând separat dedesubt.
- Ora de sfârșit („until 14:00”) e scrisă cu albastru, ca timer-ul; sub ea stau icon-ul de calendar și numele evenimentului.
- Când rulează și un timer, timpul rămas ia locul orei de sfârșit; icon-ul de calendar și numele evenimentului rămân sub el.
- Cât evenimentul e doar planificat (termostatul a pornit înainte, dar evenimentul nu a început), ora rămâne albastră. Din momentul în care evenimentul a început, se schimbă în verdele folosit de `calendar-card-pro` pentru evenimentul activ acum.

### Icon activ când termostatul e pornit din alt motiv (2026-12-07)

- Icon-ul dispozitivului are culoarea activă când termostatul chiar e pornit, indiferent de motiv: timer, eveniment, programul propriu sau temperatura scăzută sub minim.
- Culoarea icon-ului ține doar de starea reală a termostatului, nu de timer sau calendar.

### Interval de verificare per dispozitiv (2026-12-07)

- Intervalul la care un dispozitiv activ este verificat și readus la setările de confort se alege în configurarea fiecărui dispozitiv, în minute.
- Implicit 15 minute; minimum 1 minut.

### Temperatura curentă evidențiată (2026-12-08)

- În lista de pe card, temperatura curentă a fiecărui dispozitiv e scrisă cu bold, ca să văd rapid câte grade sunt acum în fiecare cameră.

### Două evenimente la rând pe același dispozitiv (2026-12-13)

- Când un eveniment e în progres și următorul e deja în intervalul de pornire dinainte, cardul arată evenimentul în progres: numele lui, cu verde, și ora lui de sfârșit.
- Când evenimentul în progres se termină, cardul trece la următorul: albastru până începe, cu ora lui de sfârșit.
- Dispozitivul rămâne activ fără întrerupere între cele două evenimente.

### Animație pe butoanele de durată (2026-12-21)

- Butoanele de durată ale timerelor au o animație la mouse-over.

### Altă temperatură din card (2026-12-21)

- Click pe temperatura setată (ținta, ex. `22.5 °C → 21.5 °C · Auto`) deschide un selector de temperatură, cu pas de 0.5 °C.
- Temperatura țintă își schimbă puțin culoarea la mouse-over, ca să se vadă că e clicabilă.
- Pot alege ca temperatura să fie valabilă doar acum: dispozitivul rămâne la ea cât timp e pornit de timer sau eveniment, inclusiv dacă pornesc alt timer între timp. Când dispozitivul revine, data viitoare folosește iar temperatura de confort.
- Sau o pot salva ca temperatură de confort (Comfort temperature) a dispozitivului.
- Când dispozitivul nu e pornit, pot doar s-o salvez ca temperatură de confort.

### README, imagini și release (2026-12-28)

- Automatizările vechi (YAML-urile și capturile lor) nu se mai păstrează în repo; în `docs/examples` rămân doar imaginile folosite în README.
- README-ul are imagini actuale ale cardului și GIF-uri pentru: pornirea unui timer, schimbarea temperaturii de confort, un eveniment din calendar.
- README-ul are linkuri către release-uri și downloads, și către Buy Me a Coffee, sus și jos.
- Un document în `docs/` descrie cum se face un release și ce presupune.

### Fahrenheit (2026-12-29)

- Integrarea și cardul funcționează și pe un Home Assistant care folosește °F: valori implicite, limite, formular, entități, acțiunea `set_temperature` și card.

### Verificări pe PR-uri și formatare (2026-12-29)

- Pe fiecare pull request rulează testele și validările, cu un singur rezultat final (`pr.yml`).
- Codul are formatare automată, cu uneltele uzuale pentru integrări Home Assistant, și o verificare a ei în CI.

### Imaginile din README ca în Home Assistant (2026-12-30)

- Icon-ul dispozitivului e galben doar cât căldura rulează chiar acum; altfel e albastru simplu, inclusiv când temperatura dorită e deja atinsă în timpul unui timer sau eveniment.
- Imaginile generate pentru README arată ca un card real din Home Assistant, în tema închisă și în cea deschisă.
- `docs/releasing.md` explică cum se rulează scriptul care generează imaginile.

### Pasul temperaturii per dispozitiv (2027-01-01)

- Unele termostate acceptă pași de 0.1 °C, altele de 0.5 °C. Pasul se alege pentru fiecare dispozitiv în parte, în formularul dispozitivului: 0.1, 0.5 sau 1 °C, iar în °F doar 1 (grade întregi, cât raportează majoritatea dispozitivelor). Valoarea implicită e 0.5 °C (1 °F).
- Cu același pas se schimbă temperatura din card (butoanele − și +) și entitatea temperaturii de confort.
- Când termostatul raportează o temperatură pe un pas mai fin decât cel ales (de exemplu 20.6 cu pas 0.5), selectorul o rotunjește la pasul ales.
- Dispozitivele adăugate înainte rămân la 0.5 °C (1 °F).
- Temperatura de confort din formular trebuie să fie multiplu al pasului ales; altfel formularul dă eroare, ca termostatul să nu rotunjească altfel și să fie retrimisă la fiecare verificare.
- Dacă unitatea din Home Assistant se schimbă și pasul salvat nu mai există în ea (de exemplu 0.1 în °F), se folosește pasul implicit al unității.

### Efect la apăsarea butoanelor (2027-01-01)

- Toate butoanele cardului arată o schimbare când sunt apăsate, diferită de cea de la hover, ca să se vadă că s-a dat click pe ele.

### Testare în Docker (2027-01-01)

- `docs/docker/README.md` explică cum se rulează și se testează integrarea local, în Docker, fără publicarea unei versiuni. Fără nume personale; căile sunt relative sau cu `~`.
