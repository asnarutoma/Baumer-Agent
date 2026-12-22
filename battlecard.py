"""Baumer Product Battlecard Generator.

Generates HTML battlecards comparing Baumer products against competitors.
Competitor is auto-suggested based on the Baumer product selected.

Usage:
    python battlecard.py "LBFS-2"              # auto-suggest competitor
    python battlecard.py "PBMN" "WIKA A-10"    # explicit competitor
    python battlecard.py --list                # list all products
"""

import sys
from pathlib import Path
from html import escape

from products import BAUMER_PRODUCTS, COMPETITOR_PRODUCTS, COMPARISON_RELATIONSHIPS

DISCOVERY_QUESTIONS = [
    "What are you measuring, and what does the process need the instrument to do?",
    "What media, operating temperature and pressure will it see?",
    "What measuring range, accuracy and response time are actually required?",
    "Which process connection, wetted materials and approvals are mandatory?",
    "What output, communication protocol and supply voltage are available?",
    "What is the incumbent model, and what is driving the review or replacement?",
]

# Three product-specific COVA routes for every Baumer catalogue family.
# These are conversation prompts, not claims that a benefit is guaranteed.
# Capability is tied to a recorded product feature; outcomes are framed as
# questions so the salesperson validates the customer's actual process.
COVA_STARTERS = {
    "LBFS-2": [
        ("Capability-led", "The LBFS-2 uses frequency-sweep point-level detection across a broad range of media. Where foam, build-up or changing product has challenged your current switch, would it be useful to test whether the signal stays dependable through those conditions?"),
        ("Problem-led", "When a level switch becomes coated or the product changes, what happens to the reliability of your high- or low-level alarm? How much operator intervention or nuisance stopping does that create?"),
        ("Value-led", "If a more dependable point-level signal reduced false trips and unnecessary cleaning checks, what would that be worth on this line? We could assess whether the LBFS-2's media detection and connection options fit the actual process."),
    ],
    "LBFI": [
        ("Capability-led", "The LBFI combines adaptive frequency-sweep detection with two independently adjustable switching outputs and IO-Link on programmable versions. Could those functions give you more flexibility when one vessel handles different products or switching points?"),
        ("Problem-led", "How often do operators have to retune or work around point-level switches after a product change or when sticky media builds up? What does that mean for changeover time and confidence in the alarm?"),
        ("Value-led", "If one LBFI could provide two independently set switching points and reduce manual adjustment between products, where could that simplify your machine or tank control? We would check the exact output and approval variant first."),
    ],
    "LFFS": [
        ("Capability-led", "The LFFS is a frequency-sweep point-level family with high-temperature configurations, including a 250 mm sliding hygienic connection option. Could that combination address a level point where standard sensors cannot tolerate the process temperature?"),
        ("Problem-led", "At your hottest level-detection point, are temperature limits, cleaning cycles or difficult deposits causing premature sensor replacement or unreliable switching? Which of those is the main constraint?"),
        ("Value-led", "If a correctly configured LFFS extended sensor life or reduced maintenance at a hot process point, what would that mean for availability? We should match the exact connection, temperature and pressure limits before comparing options."),
    ],
    "PL20": [
        ("Capability-led", "The PL20 family offers adaptive trigger functionality for changing media and deposits. Could that help maintain point-level detection when the product or surface condition varies during production?"),
        ("Problem-led", "When the vessel changes from one product to another, do you see false switching or spend time teaching the level sensor again? What are the consequences for changeover and operator confidence?"),
        ("Value-led", "If adaptive point-level detection reduced nuisance alarms or manual retuning on this vessel, where would you see the biggest benefit: less downtime, fewer checks or smoother changeovers?"),
    ],
    "PLP70": [
        ("Capability-led", "The PLP70 uses potentiometric measurement for continuous level in homogeneous conductive media, including foaming or adhering products. Would a continuous signal help you control this vessel more consistently than point-level alarms alone?"),
        ("Problem-led", "How do foam, product build-up or changing surface conditions affect your current continuous-level measurement? Are you getting a stable value that the control system can actually use?"),
        ("Value-led", "If a continuous level value improved batching, inventory visibility or pump control, which process decision would benefit most? We can check conductivity, probe geometry and the required output against the PLP70 configuration."),
    ],
    "RR30": [
        ("Capability-led", "The RR30 uses 122–123 GHz free-space FMCW radar for non-contact distance measurement. Could measuring from above help where a wetted probe is undesirable, provided the vessel geometry and mounting are suitable?"),
        ("Problem-led", "Are you dealing with product build-up, aggressive media or maintenance access issues around an in-vessel level probe? Would removing the wetted measuring element solve a meaningful part of that problem?"),
        ("Value-led", "If non-contact measurement reduced cleaning or maintenance at this tank, how often would that save time? We could review the mounting position, target surface and vessel geometry before considering the RR30."),
    ],
    "PF20": [
        ("Capability-led", "The PF20H combines calorimetric flow-velocity and temperature measurement for hygienic aqueous-media applications. Could one compact measuring point give your control system the flow and temperature feedback it needs?"),
        ("Problem-led", "How are you currently confirming that hygienic water or product flow is present and at the right temperature? Are separate instruments adding installation points or maintenance?"),
        ("Value-led", "If combining flow and temperature measurement reduced instrument count or simplified a skid, where would that help most? We should confirm the medium, pipe size, hygienic connection and required flow range."),
    ],
    "PF20S": [
        ("Capability-led", "The PF20S family uses calorimetric sensing and can combine flow and temperature functions depending on the article. Could a suitable variant cover both process signals at this machine?"),
        ("Problem-led", "Do you have separate flow and temperature sensors on this line, or gaps in monitoring that make it difficult to confirm the process is operating correctly?"),
        ("Value-led", "If one correctly selected PF20S variant reduced wiring, installation space or separate sensor points, what would that simplify for your maintenance team? Let's verify the exact output and connection variant."),
    ],
    "PFT23": [
        ("Capability-led", "The PFT23 combines flow and temperature measurement and includes Glycol Smart Adaptation for changing water-glycol mixtures. Could that be useful on a cooling circuit where the mixture ratio is not always constant?"),
        ("Problem-led", "When glycol concentration or fluid temperature changes, how confident are you that your current flow monitor still reports the condition you need? What happens if the cooling circuit is under- or over-performing?"),
        ("Value-led", "If better visibility of flow and temperature helped protect cooling performance or identify an issue earlier, what equipment would that protect? We can compare the actual glycol mix, pipework and required flow range."),
    ],
    "TE2": [
        ("Capability-led", "The TE2 offers a Pt100 temperature element with either direct RTD output or an integrated 4–20 mA transmitter, alongside configurable insertion lengths. Could that help match a restricted installation to the control input you already have?"),
        ("Problem-led", "Are temperature points difficult to replace because of limited insertion space, an awkward connection or a mismatch with the PLC input? Which part is creating the most engineering work?"),
        ("Value-led", "If a correctly configured TE2 reduced wiring or made replacement easier across similar temperature points, how much standardisation could that bring? We should confirm the process connection, insertion length and temperature envelope."),
    ],
    "PBMH": [
        ("Capability-led", "The PBMH is designed for hygienic pressure measurement and fully autoclavable applications. Could that suit a pressure point exposed to repeated sterilisation cycles?"),
        ("Problem-led", "Do sterilisation or autoclave cycles affect the availability, drift or replacement frequency of your existing pressure instruments? How are you checking their performance afterwards?"),
        ("Value-led", "If a pressure transmitter designed for repeated autoclaving reduced instrument change-outs or post-cycle checks, what would that mean for production availability? Let's validate the cycle conditions and exact connection."),
    ],
    "PFMN": [
        ("Capability-led", "The PFMN uses a fully welded flush membrane and provides local touchscreen setup. Could the flush hygienic interface help where product contact surfaces and cleaning are critical?"),
        ("Problem-led", "Are pressure ports, seals or crevices creating cleaning concerns or product-retention risks on this process? How do you currently verify that the pressure connection is suitable?"),
        ("Value-led", "If a flush-membrane design simplified cleaning or reduced the number of difficult-to-clean interfaces, where would that improve your validation or maintenance workload? We should check the connection and pressure range."),
    ],
    "DLM20": [
        ("Capability-led", "The DLM20 family includes compact strain-gauge force sensors in button, inline and screw-on designs. Could one of those formats measure the compression or tensile force in your assembly without a major mechanical redesign?"),
        ("Problem-led", "How are you currently confirming the force applied during pressing, joining or testing? Are you relying on machine settings rather than measuring the actual force at the tooling?"),
        ("Value-led", "If direct force measurement improved process consistency or helped detect tooling wear before defects occur, which quality or downtime issue could it address? We can match the sensor form and force range to the fixture."),
    ],
    "PAD20": [
        ("Capability-led", "The PAD20 detects air and gas bubbles in liquid media using a dielectric-constant-based measurement. Could that give your filling or transfer process a direct indication of entrained gas?"),
        ("Problem-led", "Where do bubbles or gas pockets cause filling errors, inaccurate dosing or product-quality concerns? How are those events detected today, if at all?"),
        ("Value-led", "If bubble detection helped prevent off-spec fills or identify an upstream air-ingress issue earlier, what would that save in product and investigation time? We can check the liquid, pipe material and installation conditions."),
    ],
    "PBMN": [
        ("Capability-led", "The PBMN uses a flush diaphragm and offers hygienic process-connection options. Could that provide a more suitable pressure interface where viscous product or residue can collect around a conventional pressure port?"),
        ("Problem-led", "Do deposits, blocked pressure ports or difficult-to-clean connections affect pressure measurement on this line? How often does the instrument need inspection or cleaning?"),
        ("Value-led", "If a flush pressure interface reduced cleaning intervention or helped maintain a stable pressure signal, what would that change for production? Let's confirm the pressure range, connection, seal and temperature."),
    ],
    "PP56H": [
        ("Capability-led", "The PP56H combines a local touchscreen display with IO-Link Dual Channel and a hygienic flush-diaphragm design. Could operators benefit from local pressure visibility while the control system receives the measurement and diagnostics?"),
        ("Problem-led", "Do operators need to walk to a panel or connect a tool just to check pressure or adjust a setting? Are separate displays or communication devices adding complexity?"),
        ("Value-led", "If local indication and digital communication reduced troubleshooting time or separate hardware, where would that help your team most? We should confirm the selected pressure range and connection."),
    ],
    "PAC50S": [
        ("Capability-led", "The PAC50S measures conductivity and temperature and can be configured for concentration measurement. Could it help distinguish product, rinse water or chemical concentration directly in the process?"),
        ("Problem-led", "How do you currently decide when a rinse or CIP phase has reached the required conductivity or concentration? Are you relying on time-based steps or laboratory checks?"),
        ("Value-led", "If in-line conductivity measurement helped reduce rinse-water, chemical use or product loss during changeover, which part of the cleaning cycle offers the best opportunity? We can check the conductivity range and calibration needs."),
    ],
    "AFI4": [
        ("Capability-led", "The AFI4 uses inductive conductivity measurement and offers selectable measuring ranges and concentration functions. Could that cover a broad range of process fluids on one production line?"),
        ("Problem-led", "When different products or cleaning chemicals pass through the same line, do conductivity ranges or sensor fouling limit the reliability of your current measurement?"),
        ("Value-led", "If one configurable inductive sensor helped standardise concentration monitoring across several fluids, could that reduce instrument variety or simplify changeover control? We should confirm the media and required concentration curve."),
    ],
    "TCR6": [
        ("Capability-led", "The TCR6 offers Pt100/Pt1000 element options and can be specified for direct RTD or transmitter output in a DIN form B head. Could that fit your existing thermowell and control architecture?"),
        ("Problem-led", "Are temperature replacements slowed by inconsistent sensor elements, head connections or transmitter requirements across the plant? Where would standardisation be most useful?"),
        ("Value-led", "If a consistent TCR6 specification reduced spares variety or made maintenance replacement more straightforward, what would that mean across your temperature points? Let's check the element class, insertion length and process conditions."),
    ],
    "PF75H": [
        ("Capability-led", "The PF75H is a hygienic electromagnetic flowmeter for conductive liquids, measuring volumetric flow without moving parts in the bore. Could that suit a hygienic line where cleanability and low obstruction are important?"),
        ("Problem-led", "Are moving parts, pressure loss, cleaning access or flow accuracy concerns with your existing hygienic flowmeter? What is the main limitation in the current installation?"),
        ("Value-led", "If a correctly sized electromagnetic meter improved flow visibility while avoiding moving parts in the bore, where could that support quality or process control? We should verify conductivity, pipe size, lining and connection."),
    ],
    "PF75S": [
        ("Capability-led", "The PF75S is an industrial electromagnetic flowmeter for conductive liquids, with a published velocity range of 0.1–10 m/s. Could that cover the flow variation on your industrial water or process line?"),
        ("Problem-led", "Do changing flow rates, low-flow operation or uncertainty in totalised volume make it difficult to control this process? What is the actual minimum and maximum operating flow?"),
        ("Value-led", "If a correctly sized electromagnetic meter improved flow and consumption visibility, could that help identify leaks, balance utilities or improve process control? We should confirm conductivity, pipe size, pressure and installation conditions."),
    ],
    "PL20H": [
        ("Capability-led", "The PL20H combines adaptive point-level detection with an analogue-output-capable configuration and IO-Link. Could it give you both a dependable switching point and a signal the control system can use for additional visibility?"),
        ("Problem-led", "Does your hygienic process need more than a simple high/low alarm, particularly when product changes or deposits affect switching? What information is missing from the current signal?"),
        ("Value-led", "If one sensor provided the required point-level function plus a useful analogue or IO-Link signal, could that simplify instrumentation or improve diagnostics? We should check the exact output and hygienic connection variant."),
    ],
    "PLP70S": [
        ("Capability-led", "The PLP70S uses potentiometric continuous-level measurement for homogeneous conductive media, including low-conductivity applications. Could it provide a continuous value in a vessel where foam or adhesion challenges other methods?"),
        ("Problem-led", "Are you struggling to get a stable continuous level value in a short tank or with conductive product that foams or adheres? What happens to pump or batch control when that value becomes unreliable?"),
        ("Value-led", "If a more usable continuous level signal improved batch repeatability or reduced operator checks, which process step would benefit most? Let's confirm the medium's conductivity, probe geometry and required output."),
    ],
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap');
:root {
  --baumer-blue: #0045A5;
  --baumer-blue-mid: #4C91C6;
  --baumer-pale: #EEF5FB;
  --ink: #202B36;
  --muted: #647383;
  --line: #DCE4EB;
  --paper: #FFFFFF;
  --canvas: #F5F7F9;
  --radius: 16px;
  --radius-sm: 12px;
  --shadow: 0 8px 24px rgba(27,55,82,.055);
}
* { box-sizing: border-box; }
body { margin:0; background:var(--canvas); color:var(--ink); font:14px/1.55 'Montserrat', Arial, Helvetica, sans-serif; }
.container { max-width:1100px; margin:0 auto; padding:28px 24px 36px; }
.header { background:var(--paper); border:1px solid var(--line); border-top:5px solid var(--baumer-blue); border-radius:var(--radius); padding:22px 26px 18px; box-shadow:var(--shadow); }
.brand-row { display:flex; align-items:center; justify-content:space-between; gap:20px; margin-bottom:16px; }
.brand-logo { width:142px; height:auto; object-fit:contain; }
.brand-caption { color:var(--muted); font-size:11px; letter-spacing:.12em; text-transform:uppercase; }
.header h1 { color:var(--baumer-blue); font-size:28px; line-height:1.15; margin:0; font-weight:600; }
.header .subtitle { color:var(--muted); margin-top:5px; font-size:14px; }
.baumer-tag { display:inline-block; color:var(--baumer-blue); background:var(--baumer-pale); border:1px solid #DFEAF4; border-radius:999px; padding:6px 11px; font-size:10px; font-weight:700; letter-spacing:.04em; margin-top:12px; }
.data-warning { margin:14px 0; padding:12px 15px; background:#F7F9FB; border:1px solid #E5EBF1; border-left:3px solid var(--baumer-blue-mid); border-radius:var(--radius-sm); color:#526170; font-size:12px; }
.products { display:grid; grid-template-columns:1fr 1fr; gap:14px; margin:14px 0 18px; }
.product-card { background:var(--paper); border:1px solid var(--line); border-radius:var(--radius); padding:17px 19px; min-width:0; box-shadow:var(--shadow); }
.product-card.baumer { border-top:4px solid var(--baumer-blue); }
.product-card.competitor { border-top:4px solid #AAB5BF; }
.product-head { display:flex; align-items:center; gap:14px; }
.product-image { width:82px; height:82px; object-fit:contain; flex:0 0 82px; background:#fff; }
.product-image-placeholder { width:82px; height:82px; flex:0 0 82px; display:flex; align-items:center; justify-content:center; background:#F4F6F8; color:#8995A1; font-size:10px; text-align:center; }
.product-kicker { color:var(--muted); font-size:10px; text-transform:uppercase; letter-spacing:.12em; font-weight:700; }
.product-card h2 { color:var(--baumer-blue); font-size:18px; line-height:1.25; margin:3px 0 2px; font-weight:600; }
.product-card.competitor h2 { color:#263746; }
.part-number { color:var(--muted); font-size:11px; margin-top:3px; }
.product-summary { color:#526170; font-size:12px; margin:11px 0 0; }
.source-link { margin-top:9px; font-size:11px; }
.source-link a, .spec-source { color:var(--baumer-blue); text-decoration:none; font-weight:600; }
.source-link a:hover, .spec-source:hover { text-decoration:underline; }
.specs-section { background:var(--paper); border:1px solid var(--line); border-radius:var(--radius); padding:20px 22px; margin-top:14px; box-shadow:var(--shadow); }
.specs-section h3 { color:var(--baumer-blue); font-size:18px; font-weight:600; margin:0 0 4px; }
.section-intro { color:var(--muted); font-size:11px; margin:0 0 12px; }
.table-scroll { overflow-x:auto; border:1px solid #E5EBF1; border-radius:var(--radius-sm); }
.comparison-table { width:100%; border-collapse:separate; border-spacing:0; table-layout:fixed; }
.comparison-table th, .comparison-table td { text-align:left; vertical-align:top; padding:10px 12px; border-bottom:1px solid var(--line); overflow-wrap:anywhere; }
.comparison-table thead th { background:#F2F6FA; color:#435466; font-size:11px; font-weight:700; }
.comparison-table thead th:first-child { width:22%; }
.comparison-table tbody th { width:22%; color:#586879; background:#FAFBFC; font-size:12px; font-weight:600; }
.comparison-table tbody td { font-size:13px; color:#253544; }
.comparison-table td.baumer-col { background:#F6FAFE; }
.spec-source { display:inline-block; margin-left:5px; font-size:10px; white-space:nowrap; }
.talking-points, .discovery { background:var(--paper); border:1px solid var(--line); border-radius:var(--radius); padding:18px 21px; margin-top:14px; box-shadow:var(--shadow); }
.talking-points h3, .discovery h3 { color:var(--baumer-blue); font-size:16px; margin:0 0 8px; }
.talking-points ul { margin:0; padding-left:18px; color:#526170; }
.talking-points li { margin:5px 0; font-size:12px; }
.discovery { background:#F3F7FB; border:1px solid #E2EBF4; box-shadow:none; }
.discovery ol { margin:0; padding-left:20px; columns:2; column-gap:30px; }
.discovery li { padding:4px 0; color:#435466; font-size:12px; break-inside:avoid; }
.cova-starter { border-left:4px solid var(--baumer-blue); background:#F7FAFD; }
.cova-panel { background:#F3F7FB; border:1px solid #D9E6F2; border-left:5px solid var(--baumer-blue); border-radius:var(--radius); padding:20px 22px; margin-top:16px; box-shadow:var(--shadow); }
.cova-panel-heading { display:flex; align-items:center; justify-content:space-between; gap:14px; }
.cova-eyebrow { color:var(--baumer-blue); text-transform:uppercase; letter-spacing:.1em; font-size:9px; font-weight:800; }
.cova-panel h3 { color:var(--baumer-blue); font-size:20px; margin:2px 0 0; }
.cova-count { color:var(--baumer-blue); background:#fff; border:1px solid #D9E6F2; border-radius:999px; padding:5px 10px; font-size:10px; font-weight:700; white-space:nowrap; }
.cova-intro { color:#526170; font-size:11px; margin:8px 0 13px; }
.cova-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:10px; }
.cova-card { background:#fff; border:1px solid #DCE6EF; border-radius:11px; padding:13px 14px; }
.cova-card-label { color:var(--baumer-blue); text-transform:uppercase; letter-spacing:.08em; font-size:9px; font-weight:800; margin-bottom:6px; }
.cova-card p { color:#354656; font-size:12px; line-height:1.55; margin:0; }
.cova-panel .evidence-status { margin-top:12px; }
@media (max-width:700px) { .cova-grid { grid-template-columns:1fr; } .cova-panel-heading { align-items:flex-start; flex-direction:column; } }
.cova-starter p { margin:5px 0; }
.evidence-status { color:var(--muted); font-size:10px; margin:5px 0; }
.comparison-note { color:#536373; font-size:11px; margin:9px 0 0; }
.product-extra { margin-top:10px; border-top:1px solid var(--line); padding-top:8px; }
.product-extra summary { cursor:pointer; color:var(--baumer-blue); font-size:11px; font-weight:700; }
.product-extra-content { padding-top:5px; }
.compact-detail { margin-top:14px; padding:0; overflow:hidden; }
.compact-detail > summary { cursor:pointer; list-style:none; color:var(--baumer-blue); font-size:15px; font-weight:600; padding:15px 18px; }
.compact-detail > summary::-webkit-details-marker { display:none; }
.compact-detail > summary::after { content:"+"; float:right; font-size:19px; line-height:1; }
.compact-detail[open] > summary::after { content:"−"; }
.compact-detail .detail-body { padding:0 18px 16px; }
.compact-detail .section-intro { margin:0 0 10px; }
.compact-detail .table-scroll { margin:0; }
  .relationship-line { color:#526170; font-size:11px; margin:10px 0 0; padding:9px 11px; background:#F3F7FB; border-left:3px solid var(--baumer-blue-mid); border-radius:6px; }
.relationship-type { display:inline-block; color:var(--baumer-blue); background:#EEF5FB; border:1px solid #D8E6F3; border-radius:999px; padding:3px 8px; margin:0 6px 5px 0; font-size:9px; font-weight:800; letter-spacing:.04em; text-transform:uppercase; }
.application-fit-table { width:100%; border-collapse:collapse; }
.application-fit-table th,.application-fit-table td { padding:9px 10px; border-bottom:1px solid var(--line); text-align:left; vertical-align:top; font-size:11px; }
.application-fit-table th { width:22%; color:#526170; background:#F7F9FB; }
  .spec-detail { margin-top:4px; font-size:10px; color:var(--muted); }
  .spec-detail summary { cursor:pointer; color:var(--baumer-blue); font-weight:600; }
  .full-specs-section { padding:0; overflow:hidden; }
  .full-specs-summary { cursor:pointer; list-style:none; color:var(--baumer-blue); font-size:18px; font-weight:600; padding:20px 22px; }
  .full-specs-summary::-webkit-details-marker { display:none; }
  .full-specs-summary::after { content:"+"; float:right; color:var(--baumer-blue); font-size:21px; line-height:1; }
  .full-specs-section[open] .full-specs-summary::after { content:"−"; }
  .full-specs-section[open] .section-intro { margin:0 22px 12px; }
  .full-specs-section[open] .table-scroll { margin:0 22px 20px; }
.footer { text-align:center; color:#82909D; font-size:10px; padding:20px 0 0; }
.footer .baumer-name { color:var(--baumer-blue); font-weight:700; }
@media (max-width:700px) {
 .container { padding:12px; }
 .products { grid-template-columns:1fr; }
 .comparison-table { min-width:640px; }
 .discovery ol { columns:1; }
 .header { padding:18px; }
 .header h1 { font-size:23px; }
}
@media print {
 body { background:#fff; }
 .container { max-width:none; padding:0; }
 .header, .product-card, .specs-section, .talking-points, .discovery { break-inside:avoid; box-shadow:none; }
 .comparison-table { font-size:10px; }
 .comparison-table th, .comparison-table td { padding:6px 8px; }
}
"""


def _normalise(value: str) -> str:
    """Normalise a search term without making assumptions about product identity."""
    return "".join(character for character in value.casefold() if character.isalnum())


def _find_unique(query: str, database: dict, baumer: bool = False) -> dict | None:
    """Prefer exact matches; accept a partial match only when it is unambiguous."""
    needle = _normalise(query.strip())
    if not needle:
        return None

    exact = []
    partial = []
    for key, data in database.items():
        searchable = [key, data.get("name", ""), data.get("part", "")]
        normalised = [_normalise(value) for value in searchable if value]
        if needle in normalised:
            exact.append((key, data))
        elif any(needle in value or value in needle for value in normalised if value):
            partial.append((key, data))

    matches = exact if exact else partial
    if len(matches) != 1:
        return None
    key, data = matches[0]
    return {**data, "key": key} if baumer else data


def find_baumer_product(query: str) -> dict | None:
    return _find_unique(query, BAUMER_PRODUCTS, baumer=True)


def find_competitor_product(query: str) -> dict | None:
    return _find_unique(query, COMPETITOR_PRODUCTS, baumer=True)


def matching_names(query: str, database: dict) -> list[str]:
    """Return candidate names for a helpful ambiguity message."""
    needle = _normalise(query.strip())
    if not needle:
        return []
    matches = []
    for key, data in database.items():
        values = [_normalise(key), _normalise(data.get("name", ""))]
        if any(needle in value or value in needle for value in values if value):
            matches.append(data.get("name", key))
    return matches


def render_product_card(product: dict, is_baumer: bool, family: str = "") -> str:
    """Render a compact product identity card; technical detail belongs in the comparison table."""
    card_class = "product-card baumer" if is_baumer else "product-card competitor"
    kicker = "Baumer instrument" if is_baumer else "Competitor instrument"
    image_html = (
        f'<img src="{escape(product["image"], quote=True)}" alt="{escape(product["name"])}" class="product-image">'
        if product.get("image")
        else '<div class="product-image-placeholder">Manufacturer image not yet verified</div>'
    )
    part = product.get("part", product.get("manufacturer", ""))
    source_links = []
    if product.get("source_url"):
        source_links.append((product.get("source_label", "Manufacturer product page"), product["source_url"]))
    source_links.extend(
        (item.get("label", "Datasheet"), item.get("url", ""))
        for item in product.get("additional_sources", [])
    )
    source_html = (
        '<p class="source-link">' + ' &nbsp;·&nbsp; '.join(
            f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'
            for label, url in source_links if url
        ) + '</p>'
        if source_links else '<p class="source-link">No manufacturer source recorded.</p>'
    )
    extra_parts = []
    if product.get("summary"):
        extra_parts.append(f'<p class="product-summary">{escape(product["summary"])}</p>')
    if product.get("comparison_note"):
        extra_parts.append(f'<p class="comparison-note">{escape(product["comparison_note"])}</p>')
    extra_parts.append(source_html)
    extra_html = (
        '<details class="product-extra"><summary>Product notes &amp; source documents</summary>'
        f'<div class="product-extra-content">{"".join(extra_parts)}</div></details>'
    )
    return f"""
    <article class="{card_class}">
      <div class="product-head">
        {image_html}
        <div>
          <div class="product-kicker">{kicker}</div>
          <h2>{escape(product["name"])}</h2>
          <div class="part-number">{escape(str(part))}</div>
        </div>
      </div>
      {extra_html}
    </article>"""



def _canonical_spec_label(product: dict, label: str, value: str = "") -> str:
    """Align genuine specification-title synonyms while keeping distinct metrics apart."""
    key = "".join(ch for ch in label.casefold() if ch.isalnum())
    family = product.get("family", "").casefold()
    value_text = str(value).casefold()
    if not value_text:
        value_text = str(product.get("specs", {}).get(label, "")).casefold()

    aliases = {
        # Process conditions.
        "processtemperature": "Process temperature",
        "processtemperatureenvelope": "Process temperature",
        "familyprocesstemperature": "Process temperature",
        "maximumprocesstemperature": "Process temperature",
        "mediumtemperature": "Process temperature",
        "maximummediumtemperature": "Process temperature",
        "processpressure": "Process pressure",
        "processpressureenvelope": "Process pressure",
        "maximumprocesspressure": "Process pressure",
        "processconnection": "Process connection",
        "processconnections": "Process connection",
        "processconnectionoptions": "Process connection",
        "connectionvariants": "Process connection",
        # Materials and hygienic finish.
        "wettedmaterial": "Wetted materials",
        "wettedmaterials": "Wetted materials",
        "wettedmaterialseals": "Wetted materials",
        "wettedmaterialorseals": "Wetted materials",
        "wettedpartsmaterial": "Wetted materials",
        "wettedlinermaterials": "Wetted materials",
        "liner": "Wetted materials",
        "linermaterial": "Wetted materials",
        "electrode": "Wetted materials",
        "electrodes": "Wetted materials",
        "electrodematerial": "Wetted materials",
        "gasket": "Wetted materials",
        "gasketmaterial": "Wetted materials",
        "seal": "Wetted materials",
        "sealmaterial": "Wetted materials",
        "wettedsensormaterial": "Wetted materials",
        "materialswettedparts": "Wetted materials",
        "surfaceroughness": "Wetted surface finish",
        "wettedsurfaceroughness": "Wetted surface finish",
        "wettedsurfacefinish": "Wetted surface finish",
        "processconnectionsurfaceroughness": "Wetted surface finish",
        # Electrical, communication and output descriptions.
        "communication": "Communication interface",
        "communicationinterface": "Communication interface",
        "digitalcommunication": "Communication interface",
        "iolink": "Communication interface",
        "output": "Output / signal",
        "outputs": "Output / signal",
        "outputsignal": "Output / signal",
        "outputtype": "Output / signal",
        "outputoptions": "Output / signal",
        "outputvariants": "Output / signal",
        "digitaloutput": "Output / signal",
        "analogueoutput": "Output / signal",
        "analogoutput": "Output / signal",
        "currentoutput": "Output / signal",
        # Timing and general operating data.
        "responsetime": "Response time",
        "stepresponse": "Response time",
        "stepresponsetime": "Response time",
        "stepresponsetimet90": "Response time",
        "supplyvoltage": "Supply voltage",
        "powersupply": "Supply voltage",
        "operatingvoltage": "Supply voltage",
        "voltagesupplyrange": "Supply voltage",
        "poweruptime": "Power-up time",
        "powerondelay": "Power-up time",
        "ambienttemperature": "Ambient temperature",
        "operatingambienttemperature": "Ambient temperature",
        "ambientoperatingtemperature": "Ambient temperature",
        "minimummediumdensity": "Minimum medium density",
        "nominaldiameters": "Nominal diameter",
        "accuracy": "Accuracy",
        "maximummeasuringerror": "Maximum measuring error",
        "maxmeasuringerror": "Maximum measuring error",
        "maxflowvelocity": "Maximum flow velocity",
        "maximumflowvelocity": "Maximum flow velocity",
        "standarderrorofmeasurement": "Standard error of measurement",
    }

    if key == "temperaturerange" and "temperature" in family:
        return "Process temperature"
    if key in aliases:
        return aliases[key]
    if key in {"protection", "protectionrating"} and value_text.strip().startswith("ip"):
        return "Ingress protection"
    if key in {"measuringrange", "pressurerange", "pressuremeasuringrange"}:
        if "pressure" in family:
            return "Pressure measuring range"
        if "flow" in family:
            return "Flow velocity range (liquids)" if any(unit in value_text for unit in ("cm/s", "m/s")) else "Flow rate range"
        if "force" in family:
            return "Force measuring range"
        if "temperature" in family:
            return "Process temperature"
        if "level" in family:
            return "Level measuring range"
    if key in {"flowmeasuringrange", "measuringrangeflow", "liquidsettingrange"}:
        if any(unit in value_text for unit in ("cm/s", "m/s")):
            return "Flow velocity range (liquids)"
        return "Flow rate range"
    if key == "liquidgreatestsensitivity":
        return "Liquid greatest sensitivity range"
    if key == "gassettingrange":
        return "Flow velocity range (gases)"
    if key == "gasgreatestsensitivity":
        return "Gas greatest sensitivity range"
    if key in {"sensor", "sensorelement", "sensorelements"} and "temperature" in family:
        return "Sensor element"
    if key in {"accuracyclass", "pt100accuracyclass", "pt100accuracyclasses"} and "temperature" in family:
        return "Sensor accuracy class"
    if key == "nominalsizes" and "flow" in family and "dn" in value_text:
        return "Nominal diameter"
    return label


def _spec_source_link(product: dict, original_label: str) -> str:
    """Show whether a field has a dedicated source or only a product-level reference."""
    sources = product.get("spec_sources", {})
    specific_url = sources.get(original_label)
    if not specific_url:
        canonical = _canonical_spec_label(product, original_label)
        specific_url = next(
            (candidate for label, candidate in sources.items()
             if _canonical_spec_label(product, label) == canonical),
            None,
        )
    if specific_url:
        return (
            f' <a class="spec-source" href="{escape(specific_url, quote=True)}" '
            'target="_blank" rel="noopener noreferrer" title="Open field-specific manufacturer source">'
            '↗ field source</a>'
        )
    product_url = product.get("source_url")
    if product_url:
        return (
            f' <a class="spec-source" href="{escape(product_url, quote=True)}" '
            'target="_blank" rel="noopener noreferrer" title="Open manufacturer product page; this is not a field-specific citation">'
            '↗ product source</a>'
        )
    return ' <span class="source-missing">source not recorded</span>'

def _comparison_specs(product: dict) -> dict:
    """Return comparison-ready specs, combining only true label synonyms."""
    result = {}
    for label, value in product.get("specs", {}).items():
        canonical = _canonical_spec_label(product, label, str(value))
        if canonical in result and value not in result[canonical]:
            result[canonical] += "; " + str(value)
        else:
            result[canonical] = str(value)
    return result


def _compact_value(label: str, value: str) -> str:
    """Retain the complete manufacturer-published value in the comparison cell."""
    return str(value).strip()


def _render_spec_value(label: str, value: str) -> str:
    """Keep the visible table concise while retaining variant-specific detail."""
    text = _compact_value(label, value)
    if label == "Process temperature" and ";" in text:
        headline, detail = text.split(";", 1)
        return (
            f'{escape(headline.strip())}'
            f'<details class="spec-detail"><summary>variant conditions</summary>'
            f'{escape(detail.strip())}</details>'
        )
    return escape(text)


def relationship_classification(relationship: str) -> str:
    """Return a concise, conservative label for the recorded comparison text."""
    text = relationship.casefold()
    if "unmapped catalogue option" in text:
        return "Unmapped option"
    if "not yet been classified" in text:
        return "Unclassified candidate"
    if "different measuring principle" in text or "different radar architecture" in text:
        return "Different measuring principle"
    if "functional alternative" in text:
        return "Functional alternative"
    if "close same-principle" in text:
        return "Close same-principle comparison"
    if "same-principle" in text:
        return "Same-principle comparison"
    if "strong" in text and ("match" in text or "equivalent" in text):
        return "Strong functional match"
    if "same principle" in text:
        return "Same-principle comparison"
    return "Mapped candidate — review application fit"


def _application_fit_html(product: dict) -> str:
    """Build a compact application-fit checklist only from recorded product data."""
    rows = []
    summary = product.get("summary")
    if summary:
        rows.append(("<strong>Product role</strong>", summary))
    points = product.get("points", [])
    if points:
        rows.append(("<strong>Application considerations</strong>", " ".join(str(point) for point in points[:3])))
    specs = product.get("specs", {})
    relevant_labels = (
        "Measuring principle", "Media characteristics", "Media dielectric constant",
        "Process temperature", "Process pressure", "Connection-specific process limits", "Connection-specific continuous process limits",
        "Process connection", "Wetted materials", "Conductivity measuring range",
        "Flow rate range", "Flow velocity range", "Output types", "Switching outputs",
        "Communication interface", "Ingress protection", "Approvals",
    )
    checks = [(label, specs[label]) for label in relevant_labels if label in specs][:7]
    if checks:
        check_text = "; ".join(f"{label}: {value}" for label, value in checks)
        rows.append(("<strong>Configuration checks</strong>", check_text))
    if not rows:
        return ""
    table_rows = "".join(
        f'<tr><th scope="row">{label}</th><td>{escape(str(value))}</td></tr>'
        for label, value in rows
    )
    return (
        '<details class="compact-detail application-fit">'
        '<summary>Application suitability &amp; configuration checks</summary>'
        '<div class="detail-body"><p class="section-intro">A screening aid based on the selected Baumer family record — not an application approval or a substitute for checking the exact article.</p>'
        f'<table class="application-fit-table"><tbody>{table_rows}</tbody></table></div></details>'
    )


def get_comparison_relationship(product_a: dict, product_b: dict) -> str:
    """Return a pair-specific relationship without implying unreviewed equivalence."""
    pair = (product_a.get("key", ""), product_b.get("key", ""))
    if product_b.get("key") in product_a.get("competitors", []):
        return COMPARISON_RELATIONSHIPS.get(
            pair,
            "Mapped candidate — the specific relationship has not yet been classified; confirm application fit.",
        )
    return "Unmapped catalogue option — exploratory comparison only; confirm application fit."

def generate_html(product_a: dict, product_b: dict) -> str:
    specs_a = _comparison_specs(product_a)
    specs_b = _comparison_specs(product_b)
    relationship = get_comparison_relationship(product_a, product_b)
    relationship_type = relationship_classification(relationship)

    # A short, stable set of sales-relevant parameters. Only genuinely shared
    # parameters are aligned; different measurement concepts remain separate.
    family = str(product_a.get("family", "")).casefold()
    if "flow" in family:
        priority = [
            "Measuring principle", "Flow rate range", "Flow velocity range (liquids)",
            "Flow velocity range (gases)", "Maximum flow velocity", "Process temperature",
            "Process pressure", "Maximum measuring error", "Accuracy", "Repeatability",
            "Process connection", "Wetted materials", "Output / signal",
            "Communication interface", "Ingress protection",
        ]
    elif "pressure" in family:
        priority = [
            "Measuring principle", "Pressure measuring range", "Process pressure",
            "Maximum measuring error", "Accuracy", "Process temperature",
            "Process connection", "Wetted materials", "Output / signal",
            "Communication interface", "Response time", "Ingress protection",
        ]
    elif "temperature" in family:
        priority = [
            "Process temperature", "Sensor element", "Sensor accuracy class",
            "Response time", "Process pressure", "Process connection",
            "Wetted materials", "Output / signal", "Communication interface",
            "Ambient temperature", "Ingress protection",
        ]
    elif "force" in family:
        priority = [
            "Force measuring range", "Measuring principle", "Accuracy",
            "Maximum measuring error", "Sensitivity", "Repeatability",
            "Process connection", "Output / signal", "Ingress protection",
        ]
    elif "liquid analysis" in family or "conductivity" in family:
        priority = [
            "Measuring principle", "Conductivity measuring range",
            "Minimum measurable conductivity", "Maximum measuring span",
            "Process temperature", "Process pressure", "Maximum measuring error",
            "Accuracy", "Response time", "Wetted materials", "Process connection",
            "Output / signal", "Communication interface", "Ingress protection",
        ]
    else:
        priority = [
            "Measuring principle", "Level measuring range", "Process temperature",
            "Process pressure", "Response time", "Wetted materials",
            "Wetted surface finish", "Process connection", "Output / signal",
            "Communication interface", "Accuracy", "Ingress protection",
        ]
    shared = [name for name in priority if name in specs_a and name in specs_b]
    # Add any further exact shared fields after the headline set, capped to avoid
    # turning a battlecard into a datasheet dump.
    shared.extend(name for name in specs_a if name in specs_b and name not in shared)
    shared = shared[:12]
    primary_shared = shared[:6]
    additional_shared = shared[6:]

    def comparison_row(name: str) -> str:
        a_value = _compact_value(name, specs_a[name])
        b_value = _compact_value(name, specs_b[name])
        return (
            f'<tr><th scope="row">{escape(name)}</th>'
            f'<td class="baumer-col">{_render_spec_value(name, a_value)}{_spec_source_link(product_a, name)}</td>'
            f'<td>{_render_spec_value(name, b_value)}{_spec_source_link(product_b, name)}</td></tr>'
        )

    rows = [comparison_row(name) for name in primary_shared]
    if not rows:
        rows.append('<tr><td colspan="3">No directly comparable specifications have been captured yet.</td></tr>')

    additional_rows = "".join(comparison_row(name) for name in additional_shared)
    additional_comparison_section = (
        '<details class="compact-detail"><summary>Additional shared specifications</summary>'
        '<div class="detail-body"><p class="section-intro">Further recorded parameters shared by both products.</p>'
        '<div class="table-scroll"><table class="comparison-table"><thead><tr>'
        f'<th>Specification</th><th>{escape(product_a["name"])}</th><th>{escape(product_b["name"])}</th>'
        f'</tr></thead><tbody>{additional_rows}</tbody></table></div></div></details>'
        if additional_rows else ""
    )

    # Preserve the complete product specification records separately from the
    # concise shared-parameter comparison above. The comparison is intentionally
    # selective; this reference table must never silently discard non-shared fields.
    all_spec_names = list(dict.fromkeys([*specs_a.keys(), *specs_b.keys()]))
    full_spec_rows = []
    for name in all_spec_names:
        a_value = specs_a.get(name)
        b_value = specs_b.get(name)
        full_spec_rows.append(
            f'<tr><th scope="row">{escape(name)}</th>'
            f'<td class="baumer-col">{_render_spec_value(name, a_value) if a_value is not None else "—"}'
            f'{_spec_source_link(product_a, name) if a_value is not None else ""}</td>'
            f'<td>{_render_spec_value(name, b_value) if b_value is not None else "—"}'
            f'{_spec_source_link(product_b, name) if b_value is not None else ""}</td></tr>'
        )
    full_specs_section = (
        '<details class="specs-section full-specs-section">'
        '<summary class="full-specs-summary">Full recorded specification reference</summary>'
        '<p class="section-intro">All specifications currently recorded for both selected product entries. '
        'A dash means that value is not recorded for that product; it does not mean zero or not applicable.</p>'
        '<div class="table-scroll"><table class="comparison-table"><thead><tr>'
        f'<th>Specification</th><th>{escape(product_a["name"])}</th><th>{escape(product_b["name"])}</th>'
        f'</tr></thead><tbody>{"".join(full_spec_rows)}</tbody></table></div></details>'
    )

    notes = []
    if product_b.get("comparison_note"):
        notes.append("Competitor context: " + product_b["comparison_note"])
    notes_html = "".join(f"<li>{escape(note)}</li>" for note in notes[:1])
    notes_section = (
        f'<details class="compact-detail talking-points"><summary>Points to keep in mind</summary>'
        f'<div class="detail-body"><ul>{notes_html}</ul></div></details>'
        if notes_html else ""
    )

    discovery_html = "".join(f"<li>{escape(q)}</li>" for q in DISCOVERY_QUESTIONS)
    discovery_section = (
        '<details class="compact-detail discovery"><summary>Discovery questions</summary>'
        f'<div class="detail-body"><ol>{discovery_html}</ol></div></details>'
    )
    cova_starters = COVA_STARTERS.get(product_a.get("key", ""), [])
    if not cova_starters and product_a.get("cova_starter"):
        cova_starters = [("Capability-led", product_a["cova_starter"])]
    cova_cards = "".join(
        f'<article class="cova-card"><div class="cova-card-label">{escape(label)}</div>'
        f'<p>{escape(prompt)}</p></article>'
        for label, prompt in cova_starters
    )
    cova_html = (
        '<section class="cova-panel">'
        '<div class="cova-panel-heading"><div><div class="cova-eyebrow">COVA Conversation Starter · Turn technical features into customer value</div>'
        '<h3>COVA conversation starters</h3></div><span class="cova-count">3 tailored approaches</span></div>'
        '<p class="cova-intro">Choose the angle that best fits the customer. Use the prompt to open a conversation, then validate the application and quantify the outcome.</p>'
        f'<div class="cova-grid">{cova_cards}</div>'
        '<p class="evidence-status">Conversation prompts are starting points, not guaranteed performance or savings claims. Confirm the exact product configuration and customer conditions.</p>'
        '</section>'
        if cova_cards else ""
    )

    application_fit_html = _application_fit_html(product_a)

    card_a = render_product_card(product_a, is_baumer=True, family=product_a.get("family", ""))
    card_b = render_product_card(product_b, is_baumer=False)
    logo_url = "https://images.seeklogo.com/logo-png/44/1/baumer-logo-png_seeklogo-446989.png"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Battlecard: {escape(product_a["name"])} vs {escape(product_b["name"])}</title>
<style>{CSS}</style>
</head>
<body>
<div class="container">
  <header class="header">
    <div class="brand-row">
      <img class="brand-logo" src="{logo_url}" alt="Baumer logo">
      <div class="brand-caption">Process sensor intelligence · UK &amp; Ireland</div>
    </div>
    <h1>Product comparison</h1>
    <div class="subtitle">{escape(product_a.get("family", "Product"))} · Baumer vs competitor</div>
    <p class="relationship-line"><span class="relationship-type">{escape(relationship_type)}</span><strong>Comparison relationship:</strong> {escape(relationship)}</p>
    <span class="baumer-tag">BAUMER UK &amp; IRELAND</span>
  </header>
  <div class="data-warning"><strong>Evidence:</strong> Where a family has multiple variants, published ranges show the overall envelope achievable across that family; one configuration may not cover every endpoint. Confirm the exact order code and its limits before quotation.</div>
  <div class="products">{card_a}{card_b}</div>
  <section class="specs-section">
    <h3>Side-by-side technical comparison</h3>
    <p class="section-intro">Shared parameters only. Different measurement concepts and test conditions are not treated as equivalent.</p>
    <div class="table-scroll">
      <table class="comparison-table">
        <thead><tr><th>Specification</th><th>{escape(product_a["name"])}</th><th>{escape(product_b["name"])}</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    {additional_comparison_section}
  </section>
  {cova_html}
  {application_fit_html}
  {full_specs_section}
  {notes_section}
  {discovery_section}
  <footer class="footer">Generated by <span class="baumer-name">Baumer Product Battlecard Generator</span> · Verify exact configuration and current manufacturer documentation before quoting.</footer>
</div>
</body>
</html>"""


def list_products() -> None:
    print("Baumer products:\n")
    current_family = None
    for key, data in BAUMER_PRODUCTS.items():
        if data["family"] != current_family:
            current_family = data["family"]
            print(f"\n  {current_family.upper()}")
        comp_list = data.get("competitors", [])
        print(f"    {key:20s} → {data['name']}")
        if comp_list:
            print(f"    {'':20s}   vs: {comp_list[0]}" + (f" (+{len(comp_list)-1} more)" if len(comp_list) > 1 else ""))
    print(f"\n  Total: {len(BAUMER_PRODUCTS)} Baumer products")
    print(f"  Competitors: {len(COMPETITOR_PRODUCTS)} products")


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] == "--list":
        list_products()
        if len(sys.argv) < 2:
            sys.exit(0)

    query_a = sys.argv[1]
    product_a = find_baumer_product(query_a)

    if not product_a:
        candidates = matching_names(query_a, BAUMER_PRODUCTS)
        print(f"Baumer product not found or ambiguous: {query_a}")
        if candidates:
            print("Possible matches: " + ", ".join(candidates))
        print("Use an exact product key/name from --list.")
        sys.exit(1)

    if len(sys.argv) >= 3:
        query_b = " ".join(sys.argv[2:])
        product_b = find_competitor_product(query_b)
        if not product_b:
            candidates = matching_names(query_b, COMPETITOR_PRODUCTS)
            print(f"Competitor not found or ambiguous: {query_b}")
            if candidates:
                print("Possible matches: " + ", ".join(candidates))
            print("Use an exact competitor key/name from --list.")
            sys.exit(1)
    else:
        comp_keys = product_a.get("competitors", [])
        available = [COMPETITOR_PRODUCTS[key] for key in comp_keys if key in COMPETITOR_PRODUCTS]
        if len(available) == 1:
            product_b = available[0]
            print(f"Suggested comparison: {product_b['name']}")
        else:
            if not available:
                print(f"No sourced competitor candidates are currently mapped for {product_a['name']}.")
                print("The Baumer entry is available, but a defensible competitor comparison has not yet been researched.")
            else:
                print(f"Choose a competitor for {product_a['name']} rather than using an arbitrary default:")
                for candidate in available:
                    print(f"  - {candidate['name']}")
                print(f'Run: python battlecard.py "{product_a["key"]}" "competitor name"')
            sys.exit(2)

    name_a = product_a["name"].replace(" ", "_").replace("/", "_")
    name_b = product_b["name"].replace(" ", "_").replace("/", "_")
    output = Path(__file__).parent / "output" / f"battlecard_{name_a}_vs_{name_b}.html"
    output.parent.mkdir(exist_ok=True)

    html = generate_html(product_a, product_b)
    output.write_text(html)
    print(f"\nBattlecard: {output}")
    print(f"Open: file://{output.absolute()}")


if __name__ == "__main__":
    main()
