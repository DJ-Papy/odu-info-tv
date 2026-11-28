// ⚠️ ARCHIVE — NE PAS RÉUTILISER
// Ce prototype repose sur des données ILLUSTRATIVES (fictives), pas sur les sources INA/CNC.
// Exemples : consommation JT croissante 9,1→12,8 %, redevance en hausse jusqu'en 2024 (supprimée en 2022).
// Il n'a pas servi à la page publiée. Conservé uniquement pour l'historique du projet. Voir archive/README.md.

import { useState } from "react";

// ══════════════════════════════════════════════════════════════
// DESIGN SYSTEM — DSFR tokens
// ══════════════════════════════════════════════════════════════
const DS = {
  blueFrance:"#000091", blueFranceLight:"#E3E3FD", blueFranceSurface:"#F5F5FE",
  redMarianne:"#E1000F", greenEmeraude:"#00A95F", greenSurface:"#B8FEC9",
  orangeTerreBattue:"#E4794A", orangeSurface:"#FFE9E6",
  grey950:"#161616", grey800:"#3A3A3A", grey625:"#666666", grey425:"#929292",
  grey200:"#E5E5E5", grey100:"#F0F0F0", grey50:"#F6F6F6", white:"#FFFFFF",
  info:"#0063CB", infoSurface:"#E8EDFF",
  success:"#18753C", successSurface:"#B8FEC9",
  warning:"#B34000", warningSurface:"#FFE9E6",
};

// ══════════════════════════════════════════════════════════════
// DATA (illustrative — remplacer par données réelles)
// ══════════════════════════════════════════════════════════════
const YEARS = [1995,2000,2005,2010,2015,2020,2024];

const DATA_PARADOXE = {
  offre:    [4.8, 4.2, 3.6, 3.1, 2.8, 2.5, 2.2],
  conso:    [9.1, 9.8,10.4,11.0,11.5,12.8,11.6],
};

const DATA_EOD = DATA_PARADOXE.conso.map((c,i) => +(c - DATA_PARADOXE.offre[i]).toFixed(1));
const DATA_RS  = DATA_PARADOXE.conso.map((c,i) => +(c / DATA_PARADOXE.offre[i]).toFixed(2));

const THEMES_2000 = [
  {theme:"Politique",  v2000:28, v2019:22},
  {theme:"Faits divers",v2000:12,v2019:18},
  {theme:"Économie",   v2000:14, v2019:11},
  {theme:"International",v2000:18,v2019:14},
  {theme:"Société",    v2000:10, v2019:16},
  {theme:"Sport",      v2000: 9, v2019:10},
  {theme:"Culture",    v2000: 9, v2019: 9},
];

const CHAINES = ["TF1","France 2","France 3","M6","Arte","BFM TV","CNews","LCI"];
const HEATMAP = [
  [5.3,4.8,4.1,3.9,2.1,8.2,9.1,7.4],
  [5.1,4.6,4.3,3.7,2.0,8.0,8.9,7.1],
  [4.9,4.5,4.0,3.5,1.9,7.8,8.7,6.9],
];
const HEATMAP_YEARS = [2019,2022,2024];

const ECOSYS = {
  years:[2010,2012,2014,2016,2018,2020,2022,2024],
  pub:  [3680,3420,3280,3190,3310,2890,3020,3150],
  redev:[3100,3200,3350,3420,3510,3600,3700,3820],
  cnc:  [ 580, 610, 640, 670, 710, 690, 730, 760],
};

const LEXIQUE = [
  {terme:"EOD",cat:"Indicateur",def:"Écart Offre/Demande = Consommation(%) − Offre(%). Mesure le déséquilibre entre ce que les chaînes proposent et ce que les Français regardent."},
  {terme:"RS",cat:"Indicateur",def:"Ratio de Surperformance = Consommation / Offre. Un RS de 5,3 signifie que les JT sont regardés 5,3× plus que leur poids dans les grilles."},
  {terme:"JT",cat:"Média",def:"Journal Télévisé. Émission d'information structurée, diffusée à heure fixe (midi, 20h…), distincte des chaînes d'info en continu."},
  {terme:"Offre TV",cat:"Média",def:"Part des journaux télévisés dans le volume total des programmes diffusés, exprimée en %."},
  {terme:"Consommation TV",cat:"Médiamétrie",def:"Part d'audience des JT dans le total des minutes regardées, mesurée par Médiamétrie (panel audimétrique)."},
  {terme:"Part d'audience",cat:"Médiamétrie",def:"Pourcentage de téléspectateurs regardant un programme parmi l'ensemble des personnes regardant la TV à cet instant."},
  {terme:"Info continue",cat:"Média",def:"Chaînes diffusant de l'information 24h/24 (BFM TV, CNews, LCI). À distinguer des JT classiques dans l'analyse de l'offre."},
  {terme:"TNT",cat:"Média",def:"Télévision Numérique Terrestre. Lancée en 2005 en France, elle a multiplié le nombre de chaînes gratuites, modifiant structurellement l'offre."},
  {terme:"Rupture 2011",cat:"Méthodologie",def:"En 2011, Médiamétrie a élargi son panel de 6 à 27 chaînes. Les séries temporelles avant/après cette date ne sont pas directement comparables."},
  {terme:"INA",cat:"Institution",def:"Institut National de l'Audiovisuel. Archive ~268 000 émissions indexées, source principale pour l'analyse de l'offre télévisuelle."},
  {terme:"Médiamétrie",cat:"Institution",def:"Organisme de mesure d'audience français. Fournit les données Médiamat (audience TV) utilisées pour la consommation."},
  {terme:"Arcom",cat:"Institution",def:"Autorité de Régulation de la Communication Audiovisuelle et Numérique. Régulateur issu de la fusion CSA + Hadopi (2022)."},
  {terme:"Frictionless Data",cat:"Technique",def:"Standard de documentation des données (datapackage.json). Utilisé dans ce projet pour décrire chaque dataset de façon interopérable."},
  {terme:"DCAT",cat:"Technique",def:"Data Catalog Vocabulary. Standard W3C pour les métadonnées de catalogues de données, requis par data.gouv.fr."},
  {terme:"SVOD",cat:"Média",def:"Subscription Video On Demand (Netflix, Disney+…). Concurrence structurelle aux JT pour le temps d'écran des Français."},
  {terme:"Magazines TV",cat:"Média",def:"Émissions de flux (reportages, débats) distinctes des JT. Inclus ou exclus selon la définition retenue de « l'information télévisée »."},
];

// ══════════════════════════════════════════════════════════════
// SHARED COMPONENTS
// ══════════════════════════════════════════════════════════════
function Card({children, accent, style}) {
  return (
    <div style={{
      background:DS.white, border:`1px solid ${DS.grey200}`,
      borderLeft: accent ? `3px solid ${accent}` : `1px solid ${DS.grey200}`,
      padding:"16px 20px", marginBottom:12, ...style
    }}>{children}</div>
  );
}

function KPI({value, label, unit, color=DS.blueFrance, bg=DS.blueFranceSurface}) {
  return (
    <div style={{background:bg, padding:"14px 12px", textAlign:"center",
      flex:"1 1 140px", minWidth:110, borderBottom:`3px solid ${color}`}}>
      <div style={{fontSize:"clamp(22px,4vw,32px)", fontWeight:800, color}}>{value}</div>
      {unit && <div style={{fontSize:10, color, fontWeight:600}}>{unit}</div>}
      <div style={{fontSize:11, color:DS.grey625, marginTop:4}}>{label}</div>
    </div>
  );
}

function Alert({type="info", title, children}) {
  const m = {
    info:    {bg:DS.infoSurface,    b:DS.info,    i:"ℹ️"},
    warning: {bg:DS.warningSurface, b:DS.warning, i:"⚠️"},
    success: {bg:DS.successSurface, b:DS.success, i:"✓"},
  };
  const s = m[type] || m.info;
  return (
    <div style={{background:s.bg, borderLeft:`3px solid ${s.b}`,
      padding:"10px 14px", marginBottom:10}}>
      {title && <div style={{fontWeight:700, fontSize:12, color:s.b, marginBottom:2}}>{s.i} {title}</div>}
      <div style={{fontSize:12, color:DS.grey800, lineHeight:1.6}}>{children}</div>
    </div>
  );
}

function Badge({text, color=DS.blueFrance, bg=DS.blueFranceLight}) {
  return (
    <span style={{display:"inline-block", padding:"2px 8px", borderRadius:4,
      fontSize:10, fontWeight:700, color, background:bg, marginRight:6, marginBottom:4}}>
      {text}
    </span>
  );
}

function ReadingGuide({children}) {
  return (
    <div style={{background:DS.blueFranceSurface, borderLeft:`3px solid ${DS.blueFrance}`,
      padding:"8px 12px", marginTop:8, marginBottom:4, fontSize:11, color:DS.grey800, lineHeight:1.6}}>
      💡 <strong>Comment lire :</strong> {children}
    </div>
  );
}

// ══════════════════════════════════════════════════════════════
// SVG LINE CHART
// ══════════════════════════════════════════════════════════════
function LineChart({series, years, h=200, yMax, title, suffix="%"}) {
  const pad = {t:14, r:16, b:28, l:52};
  const vw=700, vh=h, w=vw-pad.l-pad.r, ch=vh-pad.t-pad.b;
  const all = series.flatMap(s=>s.data).filter(v=>v!=null);
  const mx = yMax || Math.ceil(Math.max(...all)*1.15);
  const x = i => pad.l + (i/(years.length-1))*w;
  const y = v => pad.t + ch - (v/mx)*ch;
  const ticks = Array.from({length:5}, (_,i) => mx*i/4);

  return (
    <div>
      {title && <div style={{fontSize:13, fontWeight:700, color:DS.grey950, marginBottom:4}}>{title}</div>}
      <svg viewBox={`0 0 ${vw} ${vh}`} style={{width:"100%", height:"auto"}}>
        {ticks.map((v,i) => (
          <g key={i}>
            <line x1={pad.l} x2={vw-pad.r} y1={y(v)} y2={y(v)} stroke={DS.grey200} strokeDasharray="3,3"/>
            <text x={pad.l-8} y={y(v)+4} fontSize={9} fill={DS.grey425} textAnchor="end">
              {suffix==="€" ? v.toFixed(0)+" M€" : v.toFixed(0)+suffix}
            </text>
          </g>
        ))}
        {years.map((yr,i) => (
          <text key={i} x={x(i)} y={vh-6} fontSize={9} fill={DS.grey425} textAnchor="middle">{yr}</text>
        ))}
        {series.map((s,si) => {
          const pts = s.data.map((v,i) => v!=null ? `${i===0?'M':'L'}${x(i).toFixed(1)},${y(v).toFixed(1)}` : '').join(' ');
          return (
            <g key={si}>
              <path d={pts} fill="none" stroke={s.color} strokeWidth={s.primary?3:2}
                strokeDasharray={s.dash||"none"} strokeLinejoin="round"/>
            </g>
          );
        })}
      </svg>
      {/* Légende sous le graphique */}
      <div style={{display:"flex", flexWrap:"wrap", gap:"6px 18px", marginTop:6, paddingLeft:pad.l}}>
        {series.map((s,si) => {
          const last = s.data[s.data.length-1];
          return (
            <span key={si} style={{display:"flex", alignItems:"center", gap:5, fontSize:11}}>
              <span style={{display:"inline-block", width:24, height:3,
                background:s.color, borderRadius:2,
                borderTop: s.dash ? `2px dashed ${s.color}` : "none"}}/>
              <span style={{color:s.color, fontWeight:700}}>{s.label}</span>
              {last!=null && (
                <span style={{color:DS.grey625}}>
                  {suffix==="€" ? last+" M€" : last+suffix}
                </span>
              )}
            </span>
          );
        })}
      </div>
    </div>
  );
}

// ══════════════════════════════════════════════════════════════
// SVG HEATMAP
// ══════════════════════════════════════════════════════════════
function Heatmap({data, rows, cols, title}) {
  const flat = data.flat();
  const mn = Math.min(...flat), mx = Math.max(...flat);
  const cellW = 74, cellH = 32, labW = 52, labH = 20;
  const svgW = labW + cols.length*cellW + 10;
  const svgH = labH + rows.length*cellH + 10;
  // Palette : blanc (#FFF) → orange (#E4794A) → rouge Marianne (#E1000F)
  const lerp = (v) => {
    const t = (v - mn) / (mx - mn); // 0..1
    let r, g, b;
    if (t < 0.5) {
      const u = t * 2; // 0..1 dans la moitié basse
      r = Math.round(255 + u * (228 - 255)); // 255→228
      g = Math.round(255 + u * (121 - 255)); // 255→121
      b = Math.round(255 + u * (74  - 255)); // 255→74
    } else {
      const u = (t - 0.5) * 2; // 0..1 dans la moitié haute
      r = Math.round(228 + u * (225 - 228)); // 228→225
      g = Math.round(121 + u * (0   - 121)); // 121→0
      b = Math.round(74  + u * (15  - 74));  // 74→15
    }
    return `rgb(${r},${g},${b})`;
  };
  // Texte blanc si fond assez foncé
  const textColor = (v) => {
    const t = (v - mn) / (mx - mn);
    return t > 0.55 ? DS.white : DS.grey950;
  };

  return (
    <div>
      {title && <div style={{fontSize:13, fontWeight:700, marginBottom:4}}>{title}</div>}
      <svg viewBox={`0 0 ${svgW} ${svgH}`} style={{width:"100%", height:"auto", overflow:"visible"}}>
        {cols.map((c,j) => (
          <text key={j} x={labW + j*cellW + cellW/2} y={labH-4} fontSize={9}
            fill={DS.grey625} textAnchor="middle">{c}</text>
        ))}
        {rows.map((r,i) => (
          <text key={i} x={labW-4} y={labH + i*cellH + cellH/2+4} fontSize={9}
            fill={DS.grey625} textAnchor="end">{r}</text>
        ))}
        {data.map((row,i) => row.map((v,j) => (
          <g key={`${i}-${j}`}>
            <rect x={labW+j*cellW} y={labH+i*cellH} width={cellW-1} height={cellH-1}
              fill={lerp(v)} rx={2}/>
            <text x={labW+j*cellW+cellW/2} y={labH+i*cellH+cellH/2+4}
              fontSize={10} fontWeight={700} fill={textColor(v)} textAnchor="middle">{v}%</text>
          </g>
        )))}
      </svg>
    </div>
  );
}

// ══════════════════════════════════════════════════════════════
// SVG BARBELL (mutations thèmes)
// ══════════════════════════════════════════════════════════════
function Barbell({data, title}) {
  const pad = {t:20, r:120, b:10, l:110};
  const vw=700, rowH=36, vh=pad.t + data.length*rowH + pad.b;
  const allV = data.flatMap(d=>[d.v2000,d.v2019]);
  const mx = Math.ceil(Math.max(...allV)*1.1);
  const xScale = v => pad.l + (v/mx)*(vw-pad.l-pad.r);

  return (
    <div>
      {title && <div style={{fontSize:13, fontWeight:700, marginBottom:6}}>{title}</div>}
      {/* Légende */}
      <div style={{display:"flex", gap:16, marginBottom:8, fontSize:11}}>
        <span>
          <span style={{display:"inline-block", width:10, height:10, background:DS.blueFrance,
            borderRadius:1, verticalAlign:"middle", marginRight:4}}/>
          <strong style={{color:DS.blueFrance}}>2000</strong> (valeur de départ)
        </span>
        <span>
          <span style={{display:"inline-block", width:10, height:10, background:DS.redMarianne,
            borderRadius:"50%", verticalAlign:"middle", marginRight:4}}/>
          <strong style={{color:DS.redMarianne}}>2019</strong> (valeur d'arrivée)
        </span>
      </div>
      <svg viewBox={`0 0 ${vw} ${vh}`} style={{width:"100%", height:"auto"}}>
        {/* Axe X léger */}
        {[0,5,10,15,20,25,30].filter(v=>v<=mx).map((v,i)=>(
          <g key={i}>
            <line x1={xScale(v)} x2={xScale(v)} y1={pad.t-10} y2={vh-pad.b}
              stroke={DS.grey200} strokeDasharray="3,3"/>
            <text x={xScale(v)} y={pad.t-2} fontSize={8} fill={DS.grey425} textAnchor="middle">{v}%</text>
          </g>
        ))}
        {data.map((d,i) => {
          const cy = pad.t + i*rowH + rowH/2;
          const x0 = xScale(d.v2000), x9 = xScale(d.v2019);
          const up = d.v2019 > d.v2000;
          return (
            <g key={i}>
              {/* Label */}
              <text x={pad.l-8} y={cy+4} fontSize={11} fill={DS.grey800} textAnchor="end">{d.theme}</text>
              {/* Ligne */}
              <line x1={x0} x2={x9} y1={cy} y2={cy} stroke={DS.grey200} strokeWidth={2}/>
              {/* 2000 = carré */}
              <rect x={x0-5} y={cy-5} width={10} height={10} fill={DS.blueFrance} rx={1}/>
              {/* 2019 = rond */}
              <circle cx={x9} cy={cy} r={6} fill={DS.redMarianne}/>
              {/* Flèche delta */}
              <text x={Math.max(x0,x9)+14} y={cy+4} fontSize={10} fontWeight={700}
                fill={up ? DS.redMarianne : DS.greenEmeraude}>
                {up ? "▲" : "▼"}{Math.abs(d.v2019-d.v2000).toFixed(0)} pt
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

// ══════════════════════════════════════════════════════════════
// PAGES
// ══════════════════════════════════════════════════════════════

function PageParadoxe() {
  return (
    <>
      <div style={{display:"flex", flexWrap:"wrap", gap:8, marginBottom:16}}>
        <KPI value="×5,3" label="Ratio de surperformance (RS)" unit="en 2024" color={DS.redMarianne} bg={DS.orangeSurface}/>
        <KPI value="+9,4 pt" label="Écart Offre/Demande (EOD)" unit="en 2024" color={DS.redMarianne} bg={DS.orangeSurface}/>
        <KPI value="−54%" label="Offre JT depuis 1995" color={DS.blueFrance}/>
        <KPI value="+27%" label="Conso JT depuis 1995" color={DS.greenEmeraude} bg={DS.greenSurface}/>
      </div>

      <Card accent={DS.blueFrance}>
        <LineChart
          title="Offre vs Consommation des JT (%)"
          series={[
            {label:"Offre",  data:DATA_PARADOXE.offre, color:DS.blueFrance,  primary:true},
            {label:"Conso",  data:DATA_PARADOXE.conso, color:DS.redMarianne, primary:true, dash:"6,3"},
          ]}
          years={YEARS} yMax={16}
        />
        <ReadingGuide>
          Deux courbes divergent : l'offre (bleu) recule de 4,8% à 2,2% sur 30 ans,
          la consommation (rouge) monte de 9,1% à 11,6%. En 2024 l'écart EOD = +9,4 pts.
        </ReadingGuide>
      </Card>

      <Card accent={DS.redMarianne}>
        <LineChart
          title="EOD — Écart Offre/Demande (pts)"
          series={[{label:"EOD", data:DATA_EOD, color:DS.redMarianne, primary:true}]}
          years={YEARS} yMax={14}
        />
        <ReadingGuide>
          Chaque valeur = consommation% − offre%. Un EOD positif signifie que les Français regardent
          les JT plus que ce que les chaînes proposent. En 2024 : +9,4 pts.
        </ReadingGuide>
      </Card>

      <Card accent={DS.orangeTerreBattue}>
        <LineChart
          title="RS — Ratio de Surperformance"
          series={[{label:"RS", data:DATA_RS, color:DS.orangeTerreBattue, primary:true}]}
          years={YEARS} yMax={8} suffix="×"
        />
        <ReadingGuide>
          RS = consommation / offre. RS = 5,3 en 2024 signifie que les JT captent
          5,3× plus d'audience que leur poids dans les grilles.
        </ReadingGuide>
      </Card>

      <Alert type="warning" title="Rupture méthodologique 2011">
        Extension du panel Médiamétrie de 6 à 27 chaînes. Les séries avant/après ne sont pas
        directement comparables — traiter comme une juxtaposition temporelle.
      </Alert>
      <Alert type="warning" title="COVID 2020">
        Pic de consommation d'information exceptionnel. Valeur à isoler dans les analyses tendancielles.
      </Alert>
    </>
  );
}

function PageThemes() {
  return (
    <>
      <Alert type="info" title="Source INA">
        ~268 424 émissions indexées. La part thématique = nb sujets(thème) / total × 100.
        Données 2000–2019 (hors COVID).
      </Alert>

      <Card accent={DS.blueFrance}>
        <Barbell data={THEMES_2000} title="Mutations thématiques des JT 2000 → 2019"/>
        <ReadingGuide>
          Chaque ligne représente un thème. Le carré bleu = part en 2000, le rond rouge = part en 2019.
          La flèche indique la variation en points. Ex : Faits divers +6 pts, Politique −6 pts.
        </ReadingGuide>
      </Card>

      <Card accent={DS.redMarianne}>
        <Heatmap
          data={HEATMAP} rows={HEATMAP_YEARS.map(String)} cols={CHAINES}
          title="RS par chaîne et par année (intensité = surperformance)"
        />
        <ReadingGuide>
          Plus la cellule est foncée, plus la chaîne surperforme en JT.
          BFM TV et CNews ont les RS les plus élevés (info continue incluse à titre de repère).
        </ReadingGuide>
      </Card>
    </>
  );
}

function PageEcosysteme() {
  return (
    <>
      <div style={{display:"flex", flexWrap:"wrap", gap:8, marginBottom:16}}>
        <KPI value="3 150" label="Recettes pub TV (M€, 2024)" unit="M€"/>
        <KPI value="3 820" label="Redevance + dotations (M€)" unit="M€" color={DS.greenEmeraude} bg={DS.greenSurface}/>
        <KPI value="760"   label="CNC — Soutien audiovisuel" unit="M€" color={DS.orangeTerreBattue} bg={DS.orangeSurface}/>
      </div>

      <Card accent={DS.blueFrance}>
        <LineChart
          title="Financement de la TV française (M€ courants)"
          series={[
            {label:"Pub",    data:ECOSYS.pub,  color:DS.redMarianne},
            {label:"Redev.", data:ECOSYS.redev,color:DS.blueFrance,  primary:true},
            {label:"CNC",    data:ECOSYS.cnc,  color:DS.greenEmeraude},
          ]}
          years={ECOSYS.years} yMax={4500} suffix="€"
        />
        <ReadingGuide>
          Trois flux de financement en M€ courants. La redevance (bleu) est en croissance régulière,
          les recettes pub (rouge) reculent depuis 2010. Le CNC (vert) reste stable.
        </ReadingGuide>
      </Card>

      <Alert type="info" title="Sources">
        IREP (recettes publicitaires) · CNC (rapport annuel) · Lois de finances (redevance/dotation).
        Données en euros courants non déflatés.
      </Alert>
    </>
  );
}

function PageDonnees() {
  const TABLE_HEADERS = ["Dataset","Source","Format","Licence","Lignes"];
  const TABLE_ROWS = [
    ["Grilles INA","INA","CSV (Latin-1, ;)","Etalab 2.0","268 424"],
    ["Audience Médiamat","Médiamétrie","Excel O&C","Propriétaire","~30 ans"],
    ["Recettes pub","IREP","PDF/XLS","Libre","2000–2024"],
    ["Financement CNC","CNC","PDF","Libre","2000–2024"],
  ];

  return (
    <>
      <Card accent={DS.blueFrance}>
        <div style={{fontSize:13, fontWeight:700, marginBottom:8}}>Sources de données</div>
        <div style={{overflowX:"auto"}}>
          <table style={{width:"100%", borderCollapse:"collapse", fontSize:12}}>
            <thead>
              <tr>{TABLE_HEADERS.map((h,j)=>(
                <th key={j} style={{textAlign:"left", padding:"6px 8px",
                  borderBottom:`2px solid ${DS.blueFrance}`, color:DS.blueFrance, fontSize:11}}>{h}</th>
              ))}</tr>
            </thead>
            <tbody>
              {TABLE_ROWS.map((row,i)=>(
                <tr key={i} style={{background: i%2===0 ? DS.grey50 : DS.white}}>
                  {row.map((c,j)=>(
                    <td key={j} style={{padding:"6px 8px", borderBottom:`1px solid ${DS.grey200}`,
                      color: j===0 ? DS.blueFrance : DS.grey800, fontSize: j===0?11:12}}>{c}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <div style={{display:"grid", gridTemplateColumns:"repeat(auto-fit,minmax(280px,1fr))", gap:12}}>
        <Card>
          <div style={{fontSize:13, fontWeight:700, marginBottom:6}}>Indicateurs</div>
          <div style={{fontSize:12, color:DS.grey800, lineHeight:1.8}}>
            <p style={{margin:"0 0 6px"}}><strong style={{color:DS.redMarianne}}>EOD</strong> = Consommation(%) − Offre(%)</p>
            <p style={{margin:"0 0 6px"}}><strong style={{color:DS.redMarianne}}>RS</strong> = Consommation / Offre. JT = ×5,3 en 2024</p>
            <p style={{margin:0}}><strong style={{color:DS.redMarianne}}>Parts INA</strong> = nb_sujets(thème) / total × 100</p>
          </div>
        </Card>
        <Card>
          <div style={{fontSize:13, fontWeight:700, marginBottom:6}}>Stack open source</div>
          <div style={{fontSize:12, color:DS.grey800, lineHeight:1.8}}>
            {["Python 3.10+ — langage principal","pandas 2.x — manipulation","Plotly + Dash 2.x — dashboard",
              "DuckDB — SQL sur CSV/Parquet","Frictionless Data — métadonnées","Git + GitHub — versioning"]
              .map((t,i)=><div key={i}><span style={{color:DS.greenEmeraude, fontWeight:700}}>+</span> {t}</div>)}
          </div>
        </Card>
      </div>

      <Alert type="info" title="Métadonnées Frictionless Data">
        Tous les datasets sont documentés via un datapackage.json (standard Frictionless Data),
        compatible DCAT pour l'intégration dans data.gouv.fr.
      </Alert>
    </>
  );
}

function PageLexique() {
  const CATS = ["Tous","Indicateur","Média","Médiamétrie","Institution","Technique","Méthodologie"];
  const [filtre, setFiltre] = useState("Tous");
  const visible = filtre==="Tous" ? LEXIQUE : LEXIQUE.filter(l=>l.cat===filtre);

  const catColor = {
    "Indicateur":   {color:DS.redMarianne,  bg:DS.orangeSurface},
    "Média":        {color:DS.blueFrance,   bg:DS.blueFranceLight},
    "Médiamétrie":  {color:DS.greenEmeraude,bg:DS.greenSurface},
    "Institution":  {color:DS.orangeTerreBattue, bg:"#FFF3EE"},
    "Technique":    {color:DS.grey625,      bg:DS.grey100},
    "Méthodologie": {color:"#6A1A9A",       bg:"#F3E5FF"},
  };

  return (
    <>
      <div style={{display:"flex", flexWrap:"wrap", gap:6, marginBottom:16}}>
        {CATS.map(c => (
          <button key={c} onClick={()=>setFiltre(c)} style={{
            padding:"4px 12px", fontSize:11, fontWeight:700, cursor:"pointer",
            border:`1px solid ${filtre===c ? DS.blueFrance : DS.grey200}`,
            background: filtre===c ? DS.blueFrance : DS.white,
            color: filtre===c ? DS.white : DS.grey800, borderRadius:2,
          }}>{c}</button>
        ))}
      </div>

      <div style={{display:"grid", gridTemplateColumns:"repeat(auto-fit,minmax(300px,1fr))", gap:10}}>
        {visible.map((l,i) => {
          const s = catColor[l.cat] || {color:DS.grey625, bg:DS.grey100};
          return (
            <Card key={i} accent={s.color}>
              <div style={{display:"flex", alignItems:"flex-start", justifyContent:"space-between", marginBottom:6}}>
                <div style={{fontSize:13, fontWeight:800, color:DS.grey950}}>{l.terme}</div>
                <Badge text={l.cat} color={s.color} bg={s.bg}/>
              </div>
              <div style={{fontSize:12, color:DS.grey800, lineHeight:1.6}}>{l.def}</div>
            </Card>
          );
        })}
      </div>
    </>
  );
}

// ══════════════════════════════════════════════════════════════
// SHELL
// ══════════════════════════════════════════════════════════════
const TABS = [
  {id:"paradoxe", label:"Le Paradoxe"},
  {id:"themes",   label:"Thèmes des JT"},
  {id:"ecosys",   label:"Écosystème"},
  {id:"donnees",  label:"Données ouvertes"},
  {id:"lexique",  label:"📖 Lexique"},
];

export default function App() {
  const [tab, setTab] = useState("paradoxe");

  return (
    <div style={{fontFamily:"Marianne,Calibri,Arial,sans-serif", background:DS.grey50, minHeight:"100vh"}}>
      {/* HEADER */}
      <header style={{background:DS.blueFrance, padding:"12px clamp(12px,4vw,40px)", color:DS.white}}>
        <div style={{fontSize:10, opacity:.7, marginBottom:2}}>data.gouv.fr · ODU Saison 4</div>
        <div style={{fontSize:"clamp(14px,3vw,20px)", fontWeight:800, letterSpacing:"-0.02em"}}>
          La Grande Inversion — Les Françaises et Français face à l'information
        </div>
        <div style={{fontSize:11, opacity:.8, marginTop:2}}>
          Paradoxe offre/demande des journaux télévisés · 1995–2024
        </div>
      </header>

      {/* NAV TABS */}
      <nav style={{background:DS.white, borderBottom:`1px solid ${DS.grey200}`,
        padding:"0 clamp(12px,4vw,40px)", display:"flex", gap:0, overflowX:"auto"}}>
        {TABS.map(t => (
          <button key={t.id} onClick={()=>setTab(t.id)} style={{
            padding:"10px 16px", fontSize:12, fontWeight:600, cursor:"pointer",
            border:"none", background:"transparent",
            color: tab===t.id ? DS.blueFrance : DS.grey625,
            borderBottom: tab===t.id ? `2px solid ${DS.blueFrance}` : "2px solid transparent",
            whiteSpace:"nowrap",
          }}>{t.label}</button>
        ))}
      </nav>

      {/* CONTENT */}
      <main style={{maxWidth:900, margin:"0 auto", padding:"20px clamp(12px,4vw,40px)"}}>
        {tab==="paradoxe" && <PageParadoxe/>}
        {tab==="themes"   && <PageThemes/>}
        {tab==="ecosys"   && <PageEcosysteme/>}
        {tab==="donnees"  && <PageDonnees/>}
        {tab==="lexique"  && <PageLexique/>}
      </main>

      {/* FOOTER */}
      <footer style={{background:DS.white, borderTop:`3px solid ${DS.blueFrance}`,
        padding:"16px clamp(12px,4vw,40px)", textAlign:"center"}}>
        <div style={{fontSize:10, color:DS.grey425}}>
          Sources : INA (Licence Ouverte Etalab 2.0) · Médiamétrie (Médiamat) · IREP · CNC
        </div>
        <div style={{fontSize:10, color:DS.grey425, marginTop:2}}>
          Projet ODU Saison 4 · data.gouv.fr · Licence Ouverte Etalab 2.0
        </div>
      </footer>
    </div>
  );
}
