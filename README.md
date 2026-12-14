# France 5G NR (`3.5 GHz` / `2100 MHz` / `700 MHz`) & 2G Sunset Open-Data Observatory

Automated weekly observatory tracking active **5G NR (`n78` 3500 MHz, `n1` 2100 MHz, `n28` 700 MHz)** and **2G/3G Sunset** radio installations across Metropolitan France from official **ANFR Open Data** (`data.anfr.fr`, *Licence Ouverte v2.0 Etalab*), paired with neutral **3GPP RAN & RF engineering interpretation**.

![France 5G NR & 2G Sunset Observatory Chart](assets/france-5g-anfr-observatory-chart.png)

---

## Why Band Split (`n78` vs `n1` vs `n28`) and 2G Shutdown Matter on the Field

1. **`3500 MHz (n78 TDD C-Band)` vs `2100 MHz (n1 FDD / DSS)`**:
   Counting "total 5G sites" without separating spectrum bands hides a massive capacity gap. `3.5 GHz` (`70 to 90 MHz` contiguous TDD bandwidth with `64T64R` Massive MIMO) delivers true multi-layer eigen-beamforming and `65 ms` MAC Beam Failure Recovery, whereas `10/15 MHz` FDD or Dynamic Spectrum Sharing (`DSS`) pays a heavy Resource Element tax to legacy 4-port LTE CRS.
2. **Exact Operator Frequency Block Boundaries (ARCEP Decisions)**:
   Regulatory block edges in `900 MHz` (`880.1 to 914.9 MHz`, ARCEP Decision `2018-1389`) and `2.1 GHz` (`1920.5 to 1979.7 MHz`, `14.8 MHz` contiguous blocks per operator, ARCEP Decision `2018-1306`) must always be verified directly against official allocation tables:
   - Live tool: **[HiCellTek Spectrum Allocations Lookup (France & Global)](https://hicelltek.com/en/spectrum-lookup/)**
3. **2G GSM 900 Turn-Down & Emergency `112` / VoLTE / VoNR Fleet Readiness**:
   As legacy `GSM 900 / 1800` transmitters are decommissioned by thousands of sites, MNOs, MVNOs, and IoT fleet managers must audit terminal `TAC` capabilities for VoLTE, VoNR, and `SIB1 ims-EmergencySupport` (`112`) before voice fallback breaks:
   - Live API & Lookup: **[HiCellTek TAC & Device Radio Capabilities Lookup](https://hicelltek.com/en/tac-lookup/)**

---

## Free Online 3GPP Decoders, Simulators & Multi-Vendor RAN Engineering Kits

### Online Protocol Decoders & Mobile Field Diagnostics ([hicelltek.com](https://hicelltek.com/en/))
- **[Free Online 3GPP Rel-19 RRC & NAS Hex Decoder](https://hicelltek.com/en/decoder/)**: Decode 2G/3G/4G/5G NR RRC and NAS messages directly in the browser (140 interfaces, zero install).
- **[UE Capability Decoder (`UE-NR-Capability` & `UE-MRDC-Capability`)](https://hicelltek.com/en/ue-capability-decoder/)**: Inspect carrier aggregation combos, `FeatureSets`, and `rrc-SegAllowed-r16` capability containers.
- **[5G NR & LTE PRB Interference Heatmap Visualizer](https://hicelltek.com/tools/nr-prb-interference-visualizer/)**: Browser-local `25 to 273 PRB` interference and PIM/IMD analyzer.
- **[HiCellTek: 5G Signal & Layer 3 on Google Play](https://play.google.com/store/apps/details?id=com.hicelltek.monitor)**: Includes **Universal Non-Root Mode** (free unlimited 2G/3G/4G/5G serving & neighbor RF KPIs, VoLTE/VoNR IMS diagnostics, LCE, GPS map) and **Multi-Chipset Expert Root Mode** (live Layer 3 RRC/NAS/SIP, L1/L2 `1024QAM`/`BWP`/`MIMO`, hardware PCI Lock, `.pcapng` Wireshark export).
- **[HiCellTek B2B Pro Field, 6-UE Bluetooth 3x2 Controller & HiCellTek Analyzer](https://hicelltek.com/en/pricing/)**: Turnkey multi-phone field benchmarking and cryptographically signed `.hlog` evidence.

### 10 Browser-Local 3GPP Simulators & 29 Multi-Vendor RAN Audit Toolkits ([takwasebai.com](https://takwasebai.com/en/))
- **[5G NR Massive MIMO 64T64R, CSI-RS, SRS & 65ms MAC BFR Calculator](https://takwasebai.com/en/calculators/5g-massive-mimo-beamforming-csi-rs-bfr-calculator/)**
- **[Ericsson vs Nokia vs Huawei Event A3 Offset & Hysteresis Scaling Converter](https://takwasebai.com/en/ericsson-nokia-huawei-event-a3-offset-scaling/)**
- **[All-Access Complete 3GPP & Multi-Vendor RAN Engineering Library (29 Kits & Packs)](https://takwasebai.com/en/pricing/)**: Printable Warm-Paper A4 guides, unlocked Excel models, and read-only multi-vendor audit checklists covering Massive MIMO 64T64R, 4G/5G DSS vs Refarming, 5G SA VoNR `RRC_INACTIVE` & Emergency 112, EN-DC `B8+n28` IMD3 & `0x03` Rank-2 cap, Segmented Rel-18 `UECapabilityEnquiry`, and Ericsson/Huawei/Nokia Carrier Aggregation.

---

## Reproducing Locally

```bash
pip install pillow
python fetch_anfr_5g_observatory.py
```

Data source: Agence Nationale des Fréquences (`data.anfr.fr`), *Licence Ouverte / Open Licence v2.0 (Etalab)*. Code licensed under MIT (`Takwa Sebai`).
