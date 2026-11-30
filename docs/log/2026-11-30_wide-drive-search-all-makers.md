# 2026-11-30 — Wide drive search: about 120 makers, and what still needs a browser

**Role(s):** engineering, purchasing

## Goal

Niels asked to extend the drive search of today
([drives from stock in Europe](2026-11-30_drives-from-stock-in-europe.md)) to every drive maker
we can find, beyond the earlier list. The peak current requirement DRV-02 is still ignored. Where
a maker's document could not be opened without a real browser, list it, so that a second search
with Chrome can read it. The prompt for that search is at the end of this entry.

## Work Done

### Short answer

- **No new drive passes every hard requirement on paper.** Four searches ran in parallel: Germany,
  Austria and Switzerland; the rest of Europe and the Americas; Japan, Korea, Taiwan and the rest
  of Asia; and China. Together they looked at about 120 makers or product lines.
- **Most drives fail on the encoder input (DRV-08).** Many Japanese and European drives read
  only their own serial protocol, EnDat, Hiperface or a resolver, and not BiSS-C. Others fail on
  the fieldbus (DRV-07: PROFINET, POWERLINK, Sercos, VARAN or a maker's own bus) or on the
  supply voltage (DRV-04).
- **Twelve drives are still open.** No hard requirement fails in what we could read, but the
  position loop rate (DRV-09) or the Bode plot tool (DRV-10) is not confirmed. The most
  promising five:
  1. **Nidec Control Techniques Digitax HD M753** (UK). Linear motors with a pole pitch
     parameter (03.055), commutation by a phasing test, a settable thermistor trip level (03.120,
     default 3,300 Ω), BiSS input, CiA 402 over EtherCAT, STO SIL 3 / PL e with a TÜV Rheinland
     certificate. Speed and position task 250 µs, so about 4 kHz: a pass without margin. Bode
     plot tool not found.
  2. **KEB COMBIVERT S6, size 07** (Germany). 230 V, 4 A, EtherCAT CiA 402, "BiSS (digital)",
     a PTC input to EN 60947-8 with a trip at 1.65 to 4 kΩ (fits the MK21), STO SIL 3 / PL e from
     TÜV Rheinland. Linear motor mode, BiSS-C frame, loop rate and Bode tool not confirmed.
  3. **LS Electric L7NHA004U** (Korea). BiSS-C and EnDat 2.2, CiA 402, pole pitch and scale
     resolution parameters, commutation without Hall sensors. BiSS frame length, loop rate, Bode
     tool and STO certificate not confirmed. Sold in Europe through IP Systèmes and Servotecnica.
  4. **Sieb & Meyer SD2S** (Germany). EtherCAT option, linear motors, "Renishaw BiSS C mode
     (unidirectional)", STO SIL 3 / PL e. The manual is not public.
  5. **NUM MDLUF007AE** with the MDLL3005M00 supply (Switzerland). Linear motors, Renishaw
     RESOLUTE BiSS (the same frame as our RSF encoder), phasing without movement, CiA 402 modes.
     Needs two modules.
- **Other open drives:** ABB MicroFlex e190, Panasonic MINAS A6BL/A6BM with the BiSS-C option
  "0C0", JAT ECOviva, Leadshine EL8-EC030L, INVT DA200A-N, Inovance SV680 (linear version),
  Weihong WSD-B1L, Parker P Series PD-04C, Afag SE-Power FS, ESA MiniECO, Kollmorgen S700.
- **Two near misses:**
  - **Chieftek cpc Will1-B3/230-E** (Taiwan): BiSS-C, 5 kHz position loop, Bode plot, no Hall
    sensors needed. But it has no STO, so it fails DRV-12.
  - **Estun ED3L-04AE** (China): BiSS-C, linear motors, Bode plot with gain and phase. But its STO
    shares an ordinary input with no safety rating, so it fails DRV-12 as written.
- **Corrections to the overview page:** Estun ED3L and Leadshine were rejected earlier for "no
  1 Vpp input". That reason is out of date, because the encoder is now BiSS-C. The Kollmorgen
  S700 was never checked.
- **MAXWELL's own pairing:** MAXWELL's MK21 wiring sheet shows a Servotronix drive. We exclude
  Servotronix. No Chinese drive recommended by MAXWELL was found.
- **New Israeli link:** Physik Instrumente (PI) builds its A-8xx controllers on ACS hardware, so
  they fall under the Israeli rule. No other new link was found.

### Open drives

NC means not confirmed in the maker's own document. NC is never a pass.

| Drive | Country | What passes in the maker's document | What is NC |
| --- | --- | --- | --- |
| Nidec CT Digitax HD M753 | UK | DRV-04 (200 V class), 05, 06, 07, 12. BiSS input. DRV-09 about 4 kHz | DRV-10. BiSS-C and 32 bits. Exact order code with ≥ 2 A rms. DRV-13 |
| KEB COMBIVERT S6 size 07 | DE | DRV-01, 04, 06, 07, 12. "BiSS (digital)" | BiSS-C frame. DRV-05, 09, 10. CSP mode |
| LS Electric L7NHA004U | KR | DRV-04, 05, 07, 13. BiSS-C, EnDat 2.2 | BiSS frame length. DRV-09, 10, 11. STO certificate. rms current |
| Sieb & Meyer SD2S 0362240DC | DE | DRV-04, linear motors, Renishaw BiSS-C mode, STO SIL 3 / PL e (brochure) | CiA 402. DRV-09, 10. PTC input. STO body |
| NUM MDLUF007AE + MDLL3005M00 | CH | DRV-04 (300 V bus), 05, RESOLUTE BiSS, CSP | Generic BiSS-C. DRV-06, 09, 10. STO body. Price of two modules |
| ABB MicroFlex e190 | CH/UK | (snippets only) BiSS, linear motors, DS402 | Everything: all ABB documents were blocked. BiSS-B or BiSS-C? |
| Panasonic MINAS A6BL/A6BM "0C0" | JP | Linear motors, STO on multifunction types, frequency response in PANATERM | Part number. BiSS-C frame. DRV-09. Phase in the plot. STO certificate. PTC |
| JAT ECOviva | DE | (product page) 230 V, BiSS, EtherCAT, STO SIL 3 / PL e "certified" | rms current. Everything else: data sheet in a JavaScript portal |
| Leadshine EL8-EC030L | CN | 230 V, 3 A rms, EtherCAT, BiSS-C, linear motors | DRV-05 without Hall, 06, 09, 10 for the EL8, 11, STO certificate. Manual links give 404 |
| INVT DA200A-N-2R8-S | CN | 230 V, 2.8 A, BiSS and EnDat 2.2, EtherCAT, linear type | DRV-06 (PT100 input only), 09, 10. STO certificate |
| Inovance SV680 linear | CN | BiSS-C on CN2, Bode plots, STO SIL 3 / PL e | Linear order code. DRV-09. PTC input |
| Weihong WSD-B1L-E04B | CN | 230 V, 2.8 A rms, BiSS-C, CiA 402, no Hall needed, CE | Encoder data bits 0 to 31 only: a 32-bit position may fail. DRV-09, 10. STO certificate. No EU sales |
| Parker P Series PD-04C | US | (snippets only) BiSS-C, EnDat 2.2, linear, CoE | Everything: PDF blocked |
| Afag SE-Power FS 1kVA | CH | (snippet only) 230 V, 5 A, EtherCAT, linear | Everything: documents on emerson.com blocked |
| ESA MiniECO | IT | (maker pages) 230 V, EtherCAT DS402, BiSS-C, STO SIL 2 | Current, linear mode, DRV-09, 10, STO body |
| Kollmorgen S700 | DE | (Pilz relabel manual) BiSS-C, STO SIL 3 / PL e | Never checked. EtherCAT version, loop rate, still sold? |

### Rejected, with the requirement that fails

| Fails | Makers and models |
| --- | --- |
| DRV-04 (bus voltage) | Danfoss VLT ISD/DSD/MSD 510, Servotecnica SVTE, Allient Pyxmos, Galil EDD, Wittenstein simco drive, ETEL AccurET VHP, Jenaer ECOSTEP, maxon EPOS4, Faulhaber MC 5010, Festo CMMT-ST, Jetter JetMove 1008, LinMot C1250 |
| DRV-05 (linear motor) | Fuji ALPHA7, Veichi SD780 (also DRV-08), Teknic ClearPath, Moog Animatics SmartMotor |
| DRV-07 (fieldbus) | Rockwell Kinetix 5100/5300, Siemens S210 and S120, B&R ACOPOS P3, Schneider Lexium 62, Sigmatek DIAS-Drive, Indel GIN-SAC4, NUM NUMDrive X, ETEL ACCURET+, Heidenhain Gen 3 |
| DRV-08 (BiSS-C input) | Moog MSD, Baumüller b maXX 3300, Harmonic Drive YukonDrive, Lenze i700, Parker Compax3, WEG SCA06, Trio DX4, Fagor BCS3D, Bonfiglioli ANG, Infranor XtrapulsPac, Mitsubishi MR-J5, Yaskawa Sigma-X (likely), Omron G5 linear |
| DRV-09 (loop rate) | Infranor XtrapulsPac (500 µs) |
| DRV-10 (Bode plot) | TG Drives TGZ-S-230-5/15 (oscilloscope only), LinMot C1450 (also phased out) |
| DRV-12 (STO) | Chieftek Will1-B3/230-E, Estun ED3L |
| Not sold new | Yokogawa DrvGIII, Pilz PMCprotego D, LinMot C1400 series |
| Israeli link | Physik Instrumente A-8xx (ACS inside), and the makers already excluded |

<details>
<summary>Makers found but not reached, and how each search worked</summary>

Found but not reached: Hanning, Berghof, Schmidhauser, Gefran, Systec, Lenze 9400, Schneider
Lexium 52, Moog DS2020 and DS2110, Kuhnke, Bachmann, Unitek BAMOCAR, ARADEX, SEW MOVIDRIVE (BiSS
likely missing), Jetter JetMove 2000, TDE Macno OPDE, Ever Elettronica, Motor Power Company Flexi
Pro, Applied Motion M5, Glentek, Western Servo Design, ORMEC, IntelLiDrives, Elmark Elmatic, Yasa
Motor, JVL, SERAD, Phase Motion Control AxN, Prodrive Technologies, ENIKA.CZ, Infranor
XtrapulsPacHP, Allient H-Drive, Sanyo Denki SANMOTION G, CKD Nikki Denso VPV, RS Automation CSD7,
HIWIN D1-N, TECO JSDG3-E, Shihlin SDP-E, Higen EDA7000, Delta ASDA-E3 and ASDA-B3, Lite-On,
Syntec, Tamagawa, THK, IAI, NSK, Toshiba, Hitachi, Bharat Bijlee, PBA Systems, HCFA, Tsino-Dynatron,
Sinee, Xinje, Raynen, Maxsine, Moons', Rtelligent, Han's Motor, Lichuan, Hollysys, Wecon, Step,
Zhongda, KPOWER, Hikrobot, Megmeet, Topband, Dorna, GSK, HNC, Laimeng LD3, Yankong.

Method: each search built a long list from web searches in several languages, distributor line
cards and trade fair lists. It then stopped each maker at the first hard fail shown in the
maker's own document, and checked the survivors further. The EtherCAT Technology Group product
guide, the best full list of EtherCAT drives, blocked this machine (403). The Nidec CT Digitax
HD claims (linear motors, pole pitch 03.055, thermistor trip level 03.120, BiSS input) were
checked by hand in the Control User Guide. Documents were read from maker sites where possible,
otherwise from copies of the maker's own document. Snippet-only evidence is marked as such and is
never a pass.

Mistake rules applied: pass or fail only from the maker's document
([loop rate mistake](../mistakes/2026-09-29_loop-rate-from-a-trade-article.md)); currents in rms
([price request mistake](../mistakes/2026-11-25_price-request-listed-a-current-we-do-not-need.md));
the encoder is the RSF AK MC 15 B of the current design.

</details>

## Decisions Made

No purchase decision. The Kollmorgen AKD2G stays the fastest drive that is known to pass.

## Open Questions

- Do the open drives pass DRV-09 and DRV-10? Most of the answers are in documents that need a
  browser. See the prompt below.
- Would a change of encoder help? RSF also sells the MC 15 family with a Panasonic protocol
  ("MC 15P"), and several drives read EnDat 2.2 but not BiSS-C (Baumüller, Moog MSD, Bosch Rexroth
  ctrlX). This would need a decision under ENC-04.

## Next Steps

Run the search below in a Claude session that has the Claude in Chrome browser extension
connected. Then update the [servo drive selection page](../servo-drive-selection.md) with all
results of today.

### Prompt for the Chrome search

````text
Repository: refaqt/aqtuator. Work on a new branch. First do the first step in CLAUDE.md.

Task: finish the servo drive search of 2026-11-30 with the Claude in Chrome browser extension.
Check first that the extension is connected. If it is not, stop and ask me to connect it.

Read first:
- docs/log/2026-11-30_wide-drive-search-all-makers.md (this search, the open drives)
- docs/log/2026-11-30_drives-from-stock-in-europe.md (stock search, Festo questions)
- modules/compact-stage/architecture/motor-drive.sysml (requirements DRV-01 to DRV-13)
- the skill source-documents

Rules:
- Ignore DRV-02 (peak current). DRV-01 is at least 2.0 A rms continuous. Convert peak values
  to rms.
- Encoder: RSF AK MC 15 B, BiSS-C unidirectional, 32 position bits, 2 status bits (error and
  warning, active low), 6-bit CRC (polynomial 0x43, sent inverted), 0.1 µm step. The drive must
  read it directly, with no converter box.
- DRV-09 is the POSITION loop rate, at least 4 kHz. Not the current loop, the speed loop or the
  EtherCAT cycle. If the manual says the position loop runs in the speed task, quote that line.
- DRV-10 needs a measured Bode plot with gain AND phase in the maker's own software. An
  oscilloscope or an FFT alone fails.
- Pass or fail only from the maker's own document. Quote the document name, version and page.
  If the page does not answer, write NC.
- In the browser, only read. Do not log in, register, accept terms, fill in a download form or
  order without asking me first. If a document needs a login or a form, list it and move on.
- No Israeli suppliers. Report any new Israeli link (owner, design or relabel).

Documents to read, most promising first:

1. Nidec Control Techniques Digitax HD M753 (EtherCAT).
   - Connect software help or user guide:
     https://acim.nidec.com/en-US/drives/control-techniques/Products/Software/Commissioning/Connect
   - Digitax HD M75X Installation and Technical Guide.
   Questions: Does Connect or Machine Control Studio measure a Bode plot (gain and phase)? Is
   "BiSS (13)" BiSS-C unidirectional, and can it read 32 position bits with CRC? Which
   200 V model gives at least 2 A rms continuous, and at which switching frequency? Is the
   position loop rate stated directly? Following error, encoder fault and software limit trips
   (DRV-13)?

2. KEB COMBIVERT S6 (size 07, 230 V).
   - https://www.keb-automation.com/products/drive-technology/frequency-inverters-servo-drives/servo-drive-combivert-s6
   - S6 programming or parameter manual, and the COMBIVIS 6 help.
   Questions: Is "BiSS (digital)" BiSS-C, and does it read our 32+2+6 frame? Linear motor mode
   and commutation without Hall sensors? Position loop period? Bode or frequency response tool
   in COMBIVIS 6? Is CSP (cyclic synchronous position) supported?

3. LS Electric L7NHA004U.
   - LS Electric download centre (ls-electric.com): L7NH 200 V manual, Drive CM manual, STO
     certificate.
   - https://www.zagroselec.ir/stfiles/getappdocument/1/true/8d87a1e4-bc04-412d-8c73-f9e16039f053.pdf
   Questions: BiSS-C frame length setting (the manual names only "single-turn" and "multi-turn
   16-bit")? Position loop rate? Bode plot in Drive CM? STO testing body and certificate? Is
   3.0 A rated an rms value? Single-phase 230 V on the 400 W model? CE declaration?

4. Sieb & Meyer SD2S 0362240DC.
   - https://www.sieb-meyer.de/produkte/servoverstaerker/servoverstaerker-sd2s
   - Hardware description D-00000167.2 (2023-04-24), section 8.6.12 "RENISHAW BiSS C Mode
     (Unidirectional)", and the drivemaster2 manual.
   Questions: CiA 402? Generic BiSS-C or Renishaw only, and bit lengths? Loop rates? Bode plot
   in drivemaster2? PTC input (the brochure says only "Thermokontakte")? STO certificate?

5. NUM MDLUF007AE with MDLL3005M00.
   - https://num.com/products/drives : MDLUF installation and commissioning manual.
   Questions: Generic BiSS-C or RESOLUTE only? CiA 402 or only the NUM device profile? Loop
   rate? Bode plot? PTC input? STO certifying body? Price of both modules?

6. ABB MicroFlex e190 (MFE190-03xx-2).
   - https://library.e.abb.com/public/3140beb4e929461a80cd4e9c861575b6/3AXD50000037326_MicroFlex_e190_User_Manual_RevF_EN.pdf
   - https://www.abb.com/global/en/areas/motion/drives/expertise-technology/servo-e190-e180-faq
   Questions: Does X8 read BiSS-C or only BiSS-B? 32 bits with CRC? Position loop rate? Bode
   plot in Mint WorkBench? Linear commutation without Hall sensors? PTC trip level? STO
   certificate and testing body? EU Declaration of Conformity?

7. Panasonic MINAS A6BL / A6BM with the BiSS-C option "0C0".
   - https://industry.panasonic.com/global/en/downloads?tab=manual&series_cd=3889
   - https://industry.panasonic.com/global/en/downloads?tab=catalog&series_cd=3889
   Questions: Exact EtherCAT part number with BiSS-C (frame C or larger)? BiSS-C frame length,
   status bits and CRC? Position loop rate? Does PANATERM show gain and phase? STO
   certificate? PTC input?

8. JAT (Jenaer Antriebstechnik) ECOviva.
   - https://jat-gmbh.info/deliverypublic/#/link?id=7592&lang=de-DE
   Questions: rms current per axis? BiSS-C? CiA 402? Position loop rate? Bode plot in the setup
   software? Linear motor and commutation without Hall sensors? PTC input? STO certificate?
   Also the ECOVARIO 414 data sheet and STO certificate.

9. Kollmorgen S700 (never checked).
   - kollmorgen.com product page and S700 instruction manual; Kollmorgen webhelp.
   Questions: Is it still sold new? EtherCAT version with CiA 402? BiSS-C on X1? Position loop
   rate? Bode plot in DriveGUI? STO certificate? Which model gives at least 2 A rms on 230 V?

10. Inovance SV680 linear version (SV680LN).
    - Inovance download centre (inovance.com or inovance.eu): 《SV680LN直驱电机伺服功能手册》
      CN-A02 and the SV680 Hardware Guide.
    - https://max.book118.com/html/2024/0820/7153116052006144.shtm (preview copy)
    Questions: Linear order code? BiSS-C on CN2 as the motor encoder, and how many bits?
    Position loop period? PTC input?

11. Leadshine EL8-EC030L.
    - leadshine.com download list: EL8-L user manual (the old links give 404).
    Questions: Loop period? BiSS-C frame length and CRC? Commutation without Hall sensors? PTC?
    STO certificate? Bode plot for the EL8 in Motion Studio 2? CE?

12. INVT DA200A-N-2R8-S.
    - https://files.invt.com.cn/20260119/%E8%8B%B1%E5%A8%81%E8%85%BE%E4%BC%BA%E6%9C%8D%E4%BA%A7%E5%93%81%E7%BB%BC%E5%90%88%E6%A0%B7%E6%9C%AC-202601V3.0.pdf
    - https://www.invt.com/manual-download (DA200A manual EN V1.1)
    Questions: Loop rates? Frequency response with phase? STO certificate (TÜV)? Can the motor
    temperature input read a PTC? EU distributor?

13. Parker P Series PD-04C / PD-10C (EtherCAT).
    - https://www.parker.com/content/dam/Parker-com/Literature/Electromechanical-North-America/CATALOGS-BROCHURES/PSeries/PDriveSpecs_ECAT.pdf
    - https://ph.parker.com/us/en/pd-10c-single-axis-servo-drive-with-ethercat-interface-6-75a-1-230vac-2-5kva
    Questions: rms currents, loop rate, Bode tool, STO certificate, thermal input, linear
    commutation without Hall sensors.

14. Afag SE-Power FS 1kVA.
    - https://www.emerson.com/documents/automation/operating-manual-servo-controller-se-power-aventics-en-10430172.pdf
    - https://www.emerson.com/documents/automation/ethercat-manual-se-power-aventics-en-10436926.pdf
    Questions: BiSS-C? Loop rates? Bode plot? PTC? STO certificate? CiA 402?

15. Smaller leads. Read only the data sheet; stop at the first hard fail.
    - ESA MiniECO: https://www.esa-automation.com/en/products/drives-and-motors/drives/minieco/
    - Prodrive Technologies servo drive catalogue (Cygnus, Apogee): https://prodrive-technologies.com/motion/products/servo-drives
    - Infranor XtrapulsPacHP and XtrapulsCD1-pm (pdf.directindustry.com)
    - SERAD SMD and IMD: https://www.directindustry.com/prod/serad/product-16052-2459720.html
    - Phase Motion Control AxN: is there a 230 V model with at least 2 A rms?
    - TG Drives TGZ GUI, newest version (tgdrives.cz Downloads): any Bode plot or linear motor setup?
    - Weihong iMotion 2.0 help (weihong.com.cn/en/products/detail/129): Bode with phase? Does a
      32-bit BiSS position work, when parameter P07.26 allows 0 to 31 bits?
    - Sanyo Denki SANMOTION G manuals M0020420F, M0020413 and M0020418 (search.sanyodenki.com)
    - RS Automation CSD7 EtherCAT manual (rsautomation.co.kr)
    - TECO JSDG3-E catalogue and manual (industrialproducts.teco.com.tw)
    - HIWIN D1-N data sheet: is it still sold new?
    - CKD Nikki Denso τlinear catalogue: https://nikkidenso.co.jp/catalog/dl/tau-linear_202503.pdf
    - HCFA Y7S catalogue (website.hcfa.cc:20080) and SV760 manual
    - Tsino-Dynatron CoolDrive manuals (tsino-dynatron.com); check also for an Israeli link
    - Sinee EA350 manual (sinee.cn)
    - SEW CES11A multi-encoder card manual: https://download.sew-eurodrive.com/download/pdf/16810015.pdf (BiSS-C?)
    - LinMot F1150 data sheet (the C1400 successor)

16. Full lists, to find makers we missed:
    - EtherCAT Technology Group product guide, servo drives:
      https://www.ethercat.org/en/products/45DF61C80149429C9F2A2B2AACF302E9.htm
      Look for single-axis drives for 230 VAC that name BiSS-C and linear motors. List every
      maker that is not in the log entry above.

17. Stock, for the drives that pass: look for European sellers with stock, a price and a
    delivery time (Festo shop, RS Components, Distrelec, automation24, the maker's own shop).
    Give the URL and the date.

Output:
- A new log entry docs/log/<date>_drive-search-with-chrome.md with one row per drive: each
  requirement Pass / Fail / NC, with document and page. Then the drives that pass, with price
  and delivery. Update docs/log/README.md in the same change.
- Update docs/servo-drive-selection.md: add the drives of 2026-11-30 and fix the KEBA, Parker,
  Estun and Leadshine rows.
- Write B2 English. Commit, push, and open a draft pull request.
````
