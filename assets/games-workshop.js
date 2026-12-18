(() => {
  const GAME_LOGOS = {
    'gw-40k': 'assets/gw/warhammer-40000.svg',
    'gw-aos': 'assets/gw/warhammer-age-of-sigmar.svg',
    'gw-old-world': 'assets/gw/warhammer-the-old-world.svg',
    'gw-blood-bowl': 'assets/gw/blood-bowl.svg'
  };
  Object.entries(GAME_LOGOS).forEach(([id, src]) => {
    const heading = document.getElementById(id);
    const head = heading && heading.closest('.game-head');
    if (!head || head.querySelector('.game-logo')) return;
    const logo = document.createElement('span');
    logo.className = 'game-logo';
    logo.setAttribute('aria-hidden', 'true');
    const img = document.createElement('img');
    img.src = src;
    img.alt = '';
    img.width = 40;
    img.height = 40;
    img.loading = 'lazy';
    logo.appendChild(img);
    head.insertBefore(logo, heading);
  });

  const SVG_NS = 'http://www.w3.org/2000/svg';
  const SCALE = 10;
  const TERRAIN = [
    [16, 8, 10, 5], [34, 8, 10, 5],
    [17, 18, 7, 5], [36, 18, 7, 5],
    [23, 29, 8, 5], [34, 29, 8, 5],
    [27, 15, 6, 4]
  ];
  const OBJECTIVES = [
    [30, 36, '1'], [30, 8, '2'], [30, 22, '3'], [12, 22, '4'], [48, 22, '5']
  ];
  const BOARD_40K = { terrain: TERRAIN, objectives: OBJECTIVES };
  const BOARD_AOS = { terrain: TERRAIN, objectives: OBJECTIVES };
  const GUIDES = {
    'ork-wagon': {
      accent: '#859900',
      title: 'Blitz Brigade Gunwagon Air-Dakka battlefield plan',
      board: BOARD_40K,
      turns: [
        {
          label: 'Deploy',
          title: 'Hulls central, air in reserve',
          focus: 'Stage the Gunwagon wall so the opponent must commit real anti-tank while the Wazboms arrive uncapped.',
          notes: [
            'Deploy three Gunwagons around the centre/cover with the 30 Boyz, Painboys and Ghazghkull hidden behind them; Gretchin take home and quiet flanks.',
            'Keep both Wazbom Blastajets in strategic reserves (Flyboyz · Skyborne Loons: Aircraft do not count toward the reserve points cap).',
            'Stage Ghazghkull, the Warboss brick and 3 Deffkoptas to counter-charge flanks rather than lead turn one.'
          ]
        },
        {
          label: 'Turn 1',
          title: 'Advance 6 and stage',
          focus: 'Use Unstoppable Momentum to push Gunwagons onto mid-board cover without spending War Cry.',
          notes: [
            'Advance Gunwagons up to 6" (set the advance roll to 6) and shoot screens/light vehicles with Zzap Guns and Big Shootas.',
            'Foot-slog the 30 Boyz behind the hull wall; keep Painboy bricks healthy and Gretchin on home/quiet objectives.',
            'Send Deffkoptas wide for actions or flank pressure; hold Waaagh! until the Wazboms and Boyz can trade together.'
          ]
        },
        {
          label: 'Turn 2',
          title: 'Waaagh! — air wing arrives',
          focus: 'Call War Cry when both Wazboms, the Gunwagons and Boyz bricks all have targets.',
          notes: [
            'Bring both Wazboms in from reserves; riled Orks get a 5+ invulnerable save, Assault guns, advance-and-charge and re-rolled advances.',
            'Shoot enemy anti-tank and objective-holders first; Flyboyz gives riled Aircraft/Deffkoptas +1 to hit and a Wazbom’s Flyboss ingress riles nearby Aircraft/Deffkoptas until your next turn.',
            'Charge Boyz bricks with Green Tide’s Lethal Hits and Warboss/Painboy support; Ghazghkull and the second brick counter-punch.'
          ]
        },
        {
          label: 'Turn 3',
          title: 'Trade hulls, hold the centre',
          focus: 'Keep the Gunwagon wall between the enemy and your home objective while Gretchin score.',
          notes: [
            'Use Gunwagons as movable cover and fire platforms; do not chase grounded threats into the open.',
            'Play Impending Krunch (1 CP) when a Gunwagon charges to hand out −1 battle-shock, and Readied Brawlers if a brick disembarks.',
            'If a Wazbom is about to die near a key enemy, use Flyin’ Headbutt (1 CP) for eight 4+ mortal wounds instead of Deadly Demise.'
          ]
        },
        {
          label: 'Turn 4',
          title: 'Spread for primary',
          focus: 'Fan hulls and air wing across mid-board lanes while cheap units score and hold home.',
          notes: [
            'Move Gunwagons onto separate objectives/threat lanes; keep Zzap Guns pointed at vehicles and monsters.',
            'Use Deffkoptas and Gretchin for actions and secondaries; keep one Painboy Boyz brick as a counter-charge threat.',
            'If you splashed Wreckas, remember Grab It!: move 6" onto an objective, but that unit cannot charge or embark afterwards.'
          ]
        },
        {
          label: 'Turn 5',
          title: 'Close out the primary',
          focus: 'Maximise primary and deny the enemy home objective without overextending.',
          notes: [
            'Keep Gretchin alive on home; use remaining hulls and Wazboms to block enemy scoring lanes.',
            'Spend remaining CP on Unbridled Carnage (+1 Attack on a Boyz brick that charged) or Long, Uncontrolled Bursts vs FLY targets.',
            'If ahead, score what you hold rather than trading the last hull or Wazbom.'
          ]
        }
      ],
      units: [
        { label: '3× Gunwagons', role: 'heavy', path: [[30,34],[30,29],[29,25],[27,23],[25,22],[23,21]] },
        { label: 'Boyz 30', role: 'scoring', path: [[25,38],[25,34],[26,30],[27,25],[28,23],[29,22]] },
        { label: 'Ghaz + Boss', role: 'character', path: [[18,38],[19,33],[21,28],[23,24],[24,22],[25,20]] },
        { label: '2× Wazboms', role: 'heavy', path: [[40,36],[40,30],[36,24],[34,21],[33,19],[32,17]] },
        { label: 'Gretchin', role: 'scoring', path: [[30,40],[30,38],[30,36],[30,36],[30,36],[30,36]] },
        { label: 'Deffkoptas', role: 'support', path: [[48,36],[48,32],[46,27],[44,23],[42,21],[40,19]] },
        { label: 'Enemy castle', role: 'heavy', team: 'enemy', path: [[30,9],[30,12],[30,15],[30,17],[30,19],[30,20]] },
        { label: 'Enemy flank', role: 'scoring', team: 'enemy', path: [[10,9],[10,13],[11,17],[12,20],[14,21],[16,22]] }
      ]
    },
    'ork-bully': {
      accent: '#859900',
      title: 'Bully Boyz Meganobz Pincer battlefield plan',
      board: BOARD_40K,
      turns: [
        {
          label: 'Deploy',
          title: 'Hide bricks behind hulls & cover',
          focus: 'Keep both Meganobz bricks and monsters out of alpha-strike range; Gunwagons are the moving wall.',
          notes: [
            'Deploy three Gunwagons forward/central as cover and fire platforms; hide the two 5-Meganobz bricks behind them or terrain.',
            'Keep Ghazghkull, Mozrog and the Beastboss staged to counter-charge; 2×10 Gretchin hold home/quiet points.',
            'Put the Beast Snagga Boyz on a flank/objective as early bait and screen — do not foot-slog Meganobz into open kill zones.'
          ]
        },
        {
          label: 'Turn 1',
          title: 'Gunwagon pressure and screening',
          focus: 'Advance the hulls 6" and shoot the biggest anti-elite/anti-tank threat while staying patient.',
          notes: [
            'Advance Gunwagons 6" via Unstoppable Momentum; use Zzap Guns/Big Shootas on vehicles, monsters and elite threats.',
            'Move Beast Snagga Boyz and Gretchin to trade for early primary/actions; keep the Meganobz bricks screened.',
            'Keep Ghazghkull, Mozrog and the Beastboss outside enemy charge range, ready to pounce when a hull or screen is engaged.'
          ]
        },
        {
          label: 'Turn 2',
          title: 'Waaagh! — multi-angle charge',
          focus: 'Call War Cry when Gunwagons strip screens and both Meganobz bricks plus monsters are in charge range.',
          notes: [
            'Riled gives 5+ invulnerability, Assault guns, advance-and-charge and re-rolled advances.',
            'Charge the two Meganobz bricks into separate objectives/key threats with Ghazghkull, Mozrog and the Beastboss from other angles.',
            'Use Armed to da Teef for full hit re-rolls when riled and Too Arrogant To Die for 3+ fight-on-death while riled.'
          ]
        },
        {
          label: 'Turn 3',
          title: 'Fight-on-death grind',
          focus: 'Make the opponent chew through two bricks; every killed Meganob fights back before removal.',
          notes: [
            'Activate Too Arrogant To Die on the brick facing the most damage; Activate Hulking Brutes on the other when shooting commits.',
            'Brute Bosses’ ’Ard as Nails gives a destroyed Warboss a 2+ (riled) chance to fight on; Surly as a Squiggoth can stand the Mega Armour boss back up once per battle.',
            'Keep Gunwagons firing at the biggest threat; if one charges, play Impending Krunch for −1 battle-shock.'
          ]
        },
        {
          label: 'Turn 4',
          title: 'Monster hammer & spread',
          focus: 'Send Ghazghkull, Mozrog and the Beastboss at remaining monsters/characters while hulls spread for primary.',
          notes: [
            'Mozrog re-rolls wound rolls against Monster/Vehicle targets; the Beastboss’s Brutal But Kunnin’ adds +1 Damage melee.',
            'Fan Gunwagons across mid-board lanes or use them to block; keep Gretchin alive to secure home and quiet points.',
            'Keep one Brick in cover if the opponent still has heavy shooting; do not expose it just to chase secondary points.'
          ]
        },
        {
          label: 'Turn 5',
          title: 'Finish the score',
          focus: 'Score held objectives and deny the enemy home without trading both Meganobz bricks for a single unit.',
          notes: [
            'Use Ghazghkull/Mozrog or the healthier Brick to clear the unit that swings primary; keep the other Brick/vehicle blocking lanes.',
            'If a Gunwagon is loaded, Readied Brawlers adds an assault disembark after a normal move and Keep It Runnin’ re-embarks after fighting.',
            'If ahead, preserve the last Brick and hulls; score what you hold instead of overextending for a low-value kill.'
          ]
        }
      ],
      units: [
        { label: 'Meganobz A', role: 'heavy', path: [[22,36],[22,32],[22,27],[24,24],[26,22],[28,21]] },
        { label: 'Meganobz B', role: 'heavy', path: [[40,36],[40,32],[39,27],[37,24],[35,22],[33,21]] },
        { label: '3× Gunwagons', role: 'heavy', path: [[30,32],[30,28],[30,24],[31,22],[32,21],[34,21]] },
        { label: 'Ghaz + monsters', role: 'character', path: [[30,38],[30,34],[29,29],[28,25],[27,22],[26,20]] },
        { label: 'Beast Snagga', role: 'scoring', path: [[14,36],[14,32],[16,28],[18,25],[20,23],[22,22]] },
        { label: 'Gretchin', role: 'scoring', path: [[30,40],[30,38],[30,36],[30,36],[30,36],[30,36]] },
        { label: 'Enemy castle', role: 'heavy', team: 'enemy', path: [[30,9],[30,12],[30,15],[30,17],[30,19],[30,20]] },
        { label: 'Enemy flank', role: 'scoring', team: 'enemy', path: [[10,9],[10,13],[11,17],[12,20],[14,21],[16,22]] }
      ]
    },
    'bt-assault': {
      accent: '#b58900',
      title: 'Assault Brethren + Ironstorm battle plan',
      board: BOARD_40K,
      turns: [
        {
          label: 'Deploy',
          title: 'Screen forward, hide the bricks',
          focus: 'Use Incursors/Scouts forward while Impulsors and Sword Brethren bricks hide behind cover or the Land Raider.',
          notes: [
            'Deploy Land Raider, Gladiator Valiants and Invader ATV with overlapping fire lanes onto mid-board objectives.',
            'Hide Impulsors and both Sword Brethren bricks behind cover/Land Raider; keep the second brick and Eradicators back if going second.',
            'Use Incursors/Scouts forward to block and score early and force enemy commitment.'
          ]
        },
        {
          label: 'Turn 1–2',
          title: 'Devastator fire, then Assault',
          focus: 'Open with Devastator Doctrine if shooting lanes are good, then switch to Assault Doctrine for the charge turn.',
          notes: [
            'Devastator gives vehicles and ranged units Assault; use Land Raider, Valiants and Eradicators with Ironstorm Auto-targeters re-rolls to strip screens/anti-tank.',
            'Play Headhunter Doctrine for Lethal Hits vs Monster/Vehicle when the big melta/lascannon shot must land.',
            'Move Impulsors up behind cover; keep both bricks hidden until Assault Doctrine and Shenanigans (commit) are ready.'
          ]
        },
        {
          label: 'Charge turn 1',
          title: 'Blade of Detestation hammer',
          focus: 'Spend 1 CP on Blade of Detestation before fighting; send each brick at a separate objective or threat.',
          notes: [
            'Assault Doctrine lets Helbrecht’s brick and the second Sword Brethren brick advance and charge; Assault Mastery gives you a second Assault Doctrine later.',
            'Before fighting spend 1 CP on Blade of Detestation (roll D6 per engaged model, each 4+ causes a mortal wound, max 6).',
            'Helbrecht’s High Marshal mortals and Crusade of Wrath plus the Emperor’s Champion’s Armour of Faith/Sigismund’s Heir lead the charge; use Slayers of Abominations vs Monster/Vehicle.'
          ]
        },
        {
          label: 'Charge turn 2',
          title: 'Second Assault Doctrine',
          focus: 'Use Assault Mastery for a second Assault Doctrine turn and trade the remaining brick into a fresh target.',
          notes: [
            'Pick the second Assault Doctrine turn after the first bricks have cleared screens/objectives.',
            'Use Armour of Contempt (1 CP) on a brick facing high-AP shooting until the attacker has fought, and Gene-wrought Might for Lance/+1 AP with Assault active.',
            'Use Unsparing Execution if an enemy tries to fall back from a Sword Brethren brick (desperate escape at −1 if battle-shocked).'
          ]
        },
        {
          label: 'Turn 4',
          title: 'Trade with Duty in Death',
          focus: 'Keep the vehicle firebase alive and make a wiped brick swing back before removal.',
          notes: [
            'On an Assault Doctrine turn, Duty in Death lets destroyed Sword Brethren fight back on a 4+ (3+ while Assault is active).',
            'Keep Eradicators, ATV and Valiants shooting the biggest tanks; use Ironstorm Auto-targeters and Might of the Machine Spirit to ignore modifiers.',
            'Send Incursors/Scouts to score secondaries/actions and keep the Land Raider as a central fire platform.'
          ]
        },
        {
          label: 'Turn 5',
          title: 'Close the primal and board',
          focus: 'Hold mid-board objectives with surviving models while armor and remaining infantry cover lanes.',
          notes: [
            'Move surviving Incursors/Scouts onto quiet objectives and use them for actions; do not give up secondaries for chases.',
            'Keep tanks between the enemy and home; use Layered Ceramite (5+ FNP vs mortal wounds) if facing mortals.',
            'If ahead, play safe with Armour of Contempt and score held primary rather than spending the last brick.'
          ]
        }
      ],
      units: [
        { label: 'Impulsor 1', role: 'heavy', path: [[22,36],[22,32],[23,27],[24,23],[25,22],[26,21]] },
        { label: 'Sword B. A', role: 'character', path: [[22,34],[22,30],[24,25],[26,22],[27,21],[28,20]] },
        { label: 'Impulsor 2', role: 'heavy', path: [[38,36],[38,32],[37,27],[36,23],[35,22],[34,21]] },
        { label: 'Sword B. B', role: 'character', path: [[38,34],[38,30],[36,25],[34,22],[33,21],[32,20]] },
        { label: 'Land Raider', role: 'heavy', path: [[30,31],[30,28],[30,25],[30,23],[30,22],[30,21]] },
        { label: 'Valiants', role: 'heavy', path: [[44,32],[44,29],[43,26],[42,24],[41,22],[40,21]] },
        { label: 'Eradicators', role: 'support', path: [[16,32],[16,29],[18,26],[20,24],[22,22],[23,21]] },
        { label: 'Incursors', role: 'scoring', path: [[12,38],[12,33],[13,28],[14,24],[15,22],[16,21]] },
        { label: 'Enemy castle', role: 'heavy', team: 'enemy', path: [[30,9],[30,12],[30,15],[30,17],[30,19],[30,20]] },
        { label: 'Enemy anti-tank', role: 'support', team: 'enemy', path: [[42,10],[42,13],[41,16],[41,18],[40,20],[40,21]] }
      ]
    },
    'bt-fist': {
      accent: '#b58900',
      title: 'Fist of the God-Emperor Vow-sworn Crusader Tide battlefield plan',
      board: BOARD_40K,
      turns: [
        {
          label: 'Pre-game',
          title: 'Pick the Vow by matchup',
          focus: 'Uphold for objective/shooting games, Accept Any Challenge vs high-Toughness elites, Abhor the Witch vs Psykers.',
          notes: [
            'Uphold the Honour of the Emperor: 20-model bricks secure objectives at end of Movement while controlling and can start actions after Advancing.',
            'Accept Any Challenge: +1 to wound in melee against targets with higher Toughness than your Strength for monsters/vehicles/Custodes.',
            'Abhor the Witch: melee Precision and Lance vs Psykers; choose it only against meaningful psychic opponents.'
          ]
        },
        {
          label: 'Deploy & early',
          title: 'Flood primary, stage the counter-punch',
          focus: 'March both 20-model Crusader bricks onto objectives; hide Helbrecht’s Sword Brethren brick as the counter-charge.',
          notes: [
            'Deploy the two 20-model Crusader bricks behind cover/screens; use Incursors/Scouts forward to block and score.',
            'Keep Repulsor Executioner/Eradicators in firing lanes; hide Impulsor + Helbrecht/Judiciar/Sword Brethren behind cover.',
            'Remember Fist of the God-Emperor: when a Crusader Squad makes a surge move it can go toward the closest objective instead of a surge target.'
          ]
        },
        {
          label: 'Turn 2–3',
          title: 'Spend CP on Angels Defiant & Avowed Destruction',
          focus: 'Blunt higher-Strength attacks on the bricks and sharpen the charge with the right Fist stratagem.',
          notes: [
            'Use Angels Defiant (1 CP) when an attack with Strength greater than the brick’s Toughness targets a Crusader Squad for −1 to wound.',
            'Before a key fight use Avowed Destruction (1 CP): Lethal Hits into high-Toughness/vehicles or Sustained Hits 1 into chaff.',
            'Use Doctrinal Flexibility (1 CP) to give a specific brick Assault (advance+charge) or Tactical; time the single Assault Doctrine for the decisive charge turn.'
          ]
        },
        {
          label: 'Mid-game',
          title: 'Surge onto objectives and pin',
          focus: 'Righteous Zeal + Purge and Sanctify turns enemy shooting into unexpected objective steals.',
          notes: [
            'When a Crusader Squad survives enemy shooting destroying a model, Righteous Zeal surges D6+1" toward the closest objective with Purge and Sanctify.',
            'Use Dread Crusaders (1 CP) before an enemy charge to force a −1 battle-shock test; use Devout Push to pile/consolidate D3+3" onto objectives.',
            'Helbrecht + Judiciar’s Fights First Sword Brethren brick kills characters with For the Emperor’s Honour (Precision) and Spoor of the Unholy ignores hit modifiers.'
          ]
        },
        {
          label: 'Late game',
          title: 'Close out primary',
          focus: 'Advance multiple bricks onto contested objectives and protect home while the opponent must choose.',
          notes: [
            'Advance/charge multiple Crusader Squads onto contested points at once; use Heresy Begets Retribution to punish enemy moves within 8".',
            'Keep Grimaldus (Litanies melee re-rolls, Banner +1 advance/charge) and Helbrecht alive; use Scouts/Incursors/Jump Intercessors for secondaries.',
            'Do not trade both 20-model bricks for one unit; hold home and the objective that swings primary.'
          ]
        }
      ],
      units: [
        { label: 'Crusaders 1', role: 'scoring', path: [[20,36],[18,31],[16,26],[14,23],[13,22]] },
        { label: 'Crusaders 2', role: 'scoring', path: [[40,36],[42,31],[44,26],[46,23],[47,22]] },
        { label: 'Helbrecht brick', role: 'character', path: [[29,34],[28,30],[27,26],[25,23],[24,22]] },
        { label: 'Grimaldus', role: 'support', path: [[30,38],[30,34],[30,30],[30,26],[30,23]] },
        { label: 'Repulsor/Erads', role: 'support', path: [[50,32],[50,29],[49,26],[48,24],[47,22]] },
        { label: 'Incursors', role: 'scoring', path: [[12,38],[12,33],[13,28],[15,24],[17,22]] },
        { label: 'Enemy castle', role: 'heavy', team: 'enemy', path: [[30,9],[30,12],[30,15],[30,17],[30,19]] },
        { label: 'Enemy elite', role: 'heavy', team: 'enemy', path: [[42,10],[42,13],[41,16],[40,18],[39,20]] }
      ]
    },
    'aos-primer': {
      accent: '#d33682',
      title: 'AoS competitive battlefield primer',
      board: BOARD_AOS,
      turns: [
        {
          label: 'Deploy',
          title: 'Deploy across three lanes',
          focus: 'Spread cheap anchors and keep your main hammer hidden behind terrain near the centre.',
          notes: [
            'Put a cheap anchor on home; keep the main hammer behind terrain in the centre so it can counter-charge.',
            'Put ranged support near terrain with a firing lane; place fast flankers wide on both sides.',
            'Do not castle into one drop — force the opponent to come at you across multiple ranges.'
          ]
        },
        {
          label: 'Round 1',
          title: 'Stage without overcommitting',
          focus: 'Move cheap units onto objectives and keep hammers just outside enemy threat range.',
          notes: [
            'Move anchors and screens onto objectives; use terrain to block charges and shooting lanes.',
            'Stage the main hammer behind terrain near the centre, ready to punish an enemy overextension.',
            'Send fast flankers wide to threaten battle tactics and force the opponent to split.'
          ]
        },
        {
          label: 'Round 2',
          title: 'Contest the centre',
          focus: 'Commit the hammer when you can double-team a key enemy unit or flip the centre.',
          notes: [
            'Use double-turn/priority pressure: move the hammer and second threat to contest the centre together.',
            'Keep ranged support within terrain cover, but in range to punish the unit that moves first.',
            'Do not let a single enemy hammer catch your broad units alone.'
          ]
        },
        {
          label: 'Round 3',
          title: 'Trade screens for position',
          focus: 'Score primary with cheap bodies while hammers trade into the enemy key piece.',
          notes: [
            'Feed a cheap screen to absorb a charge, then counter-charge with the hammer.',
            'Keep flankers alive to score battle tactics; do not trade them for chips.',
            'Watch for flying/charge threats — keep 1–2 screens between the enemy and your hammer.'
          ]
        },
        {
          label: 'Round 4+',
          title: 'Close out',
          focus: 'Hold objectives, preserve the hammer and play to remaining battle tactics.',
          notes: [
            'Spread cheap units across objectives to max primary; keep one unit in reserve to backfill a lost point.',
            'Preserve the hammer if ahead; if behind, commit it to the objective that swings the score.',
            'Adapt to the battlepack and priority roll — this is a movement pattern, not a fixed deployment.'
          ]
        }
      ],
      units: [
        { label: 'Home anchor', role: 'scoring', path: [[30,37],[30,36],[30,34],[30,34],[30,34]] },
        { label: 'Main hammer', role: 'character', path: [[30,31],[28,27],[26,22],[27,22],[28,21]] },
        { label: 'Ranged support', role: 'support', path: [[40,38],[43,31],[43,26],[42,23],[41,21]] },
        { label: 'Fast flankers', role: 'heavy', path: [[14,35],[13,29],[12,22],[11,20],[12,18]] },
        { label: 'Second threat', role: 'heavy', path: [[46,35],[47,29],[48,22],[49,20],[48,18]] },
        { label: 'Enemy pressure', role: 'heavy', team: 'enemy', path: [[30,9],[30,12],[30,15],[30,17],[30,18]] },
        { label: 'Enemy flankers', role: 'scoring', team: 'enemy', path: [[5,9],[5,13],[5,18],[5,23],[5,24]] }
      ]
    }
  };

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };
  const svgEl = (tag, attrs) => {
    const node = document.createElementNS(SVG_NS, tag);
    Object.entries(attrs || {}).forEach(([key, value]) => node.setAttribute(key, value));
    return node;
  };

  const buildBattleShell = (guideId, label, hintText, controlsLabel, disclaimerText) => {
    const details = el('details', 'battle-plan');
    const summary = el('summary', '', label);
    summary.appendChild(el('span', 'battle-summary-hint', hintText));
    const body = el('div', 'battle-body');
    body.setAttribute('data-battle', guideId);
    const controls = el('div', 'battle-controls');
    controls.setAttribute('role', 'group');
    controls.setAttribute('aria-label', controlsLabel);
    const stage = el('div', 'battle-stage');
    const scroll = el('div', 'battle-map-scroll');
    scroll.appendChild(el('div', 'battle-map'));
    const notes = el('div', 'battle-notes');
    notes.setAttribute('aria-live', 'polite');
    stage.append(scroll, notes);
    body.append(controls, stage, el('p', 'battle-disclaimer', disclaimerText));
    details.append(summary, body);
    return details;
  };

  const playbookGuides = ['ork-wagon', 'ork-bully', 'bt-assault', 'bt-fist'];
  Array.from(document.querySelectorAll('#competitive-40k .playbook-card')).slice(0, playbookGuides.length).forEach((card, index) => {
    if (card.querySelector('[data-battle]')) return;
    const guideId = playbookGuides[index];
    if (!GUIDES[guideId]) return;
    const anchor = Array.from(card.querySelectorAll('.playbook-block')).find((block) => /how to play/i.test(block.textContent || '')) || card.querySelector('.playbook-block');
    const details = buildBattleShell(
      guideId,
      'Battlefield guide · deploy & each turn',
      'Interactive map · turn by turn',
      'Battlefield turn',
      'Generic teaching sketch — rotate, mirror or adjust to your mission, terrain and opponent. Not a fixed deployment diagram.'
    );
    if (anchor) anchor.after(details); else card.appendChild(details);
  });
  const aosSection = document.getElementById('competitive-aos');
  if (aosSection && !aosSection.querySelector('[data-battle="aos-primer"]')) {
    const anchor = aosSection.querySelector('.grid.two') || aosSection.querySelector('.grid') || aosSection.querySelector('.section-head');
    const details = buildBattleShell(
      'aos-primer',
      'Competitive battlefield primer · deploy & each round',
      'Interactive map · AoS movement guide',
      'Battlefield round',
      'General Age of Sigmar competitive movement primer for the current top-table meta. It is a teaching sketch, not a fixed deployment diagram — adapt to your battlepack, terrain, priority roll and opponent.'
    );
    if (anchor) anchor.after(details); else aosSection.appendChild(details);
  }

  const drawBoard = (guide, turnIndex, guideId) => {
    const board = guide.board || {};
    const terrain = board.terrain || TERRAIN;
    const objectives = board.objectives || OBJECTIVES;
    const turn = guide.turns[turnIndex];
    const svg = svgEl('svg', {
      viewBox: '0 0 600 440',
      role: 'img',
      'aria-label': guide.title + ' — ' + turn.label + ': ' + turn.title
    });
    const defs = svgEl('defs');
    [['friendly', '#2aa198'], ['enemy', '#dc322f']].forEach(([team, color]) => {
      const marker = svgEl('marker', {
        id: 'battle-arrow-' + team + '-' + guideId,
        viewBox: '0 0 10 10',
        refX: '8',
        refY: '5',
        markerWidth: '6',
        markerHeight: '6',
        orient: 'auto-start-reverse'
      });
      marker.appendChild(svgEl('path', { d: 'M 0 0 L 10 5 L 0 10 z', fill: color }));
      defs.appendChild(marker);
    });
    svg.appendChild(defs);
    svg.appendChild(svgEl('rect', { x: 0, y: 0, width: 600, height: 440, rx: 10, class: 'battle-field' }));
    svg.appendChild(svgEl('rect', { x: 2, y: 2, width: 596, height: 118, rx: 8, class: 'battle-zone-enemy' }));
    svg.appendChild(svgEl('rect', { x: 2, y: 320, width: 596, height: 118, rx: 8, class: 'battle-zone-friendly' }));
    svg.appendChild(svgEl('line', { x1: 0, y1: 220, x2: 600, y2: 220, class: 'battle-centerline' }));

    const enemyLabel = svgEl('text', { x: 12, y: 18, class: 'battle-zone-label' });
    enemyLabel.textContent = 'OPPONENT DEPLOYMENT ZONE';
    svg.appendChild(enemyLabel);
    const friendlyLabel = svgEl('text', { x: 12, y: 432, class: 'battle-zone-label' });
    friendlyLabel.textContent = 'YOUR DEPLOYMENT ZONE';
    svg.appendChild(friendlyLabel);

    terrain.forEach((rect) => {
      svg.appendChild(svgEl('rect', {
        x: rect[0] * SCALE,
        y: rect[1] * SCALE,
        width: rect[2] * SCALE,
        height: rect[3] * SCALE,
        rx: 4,
        class: 'battle-terrain'
      }));
    });

    objectives.forEach((objective) => {
      const cx = objective[0] * SCALE;
      const cy = objective[1] * SCALE;
      svg.appendChild(svgEl('circle', { cx, cy, r: 15, class: 'battle-objective' }));
      const label = svgEl('text', { x: cx, y: cy + 3.5, class: 'battle-objective-label' });
      label.textContent = objective[2];
      svg.appendChild(label);
    });

    guide.units.forEach((unit) => {
      if (turnIndex === 0) return;
      const from = unit.path[turnIndex - 1];
      const to = unit.path[turnIndex];
      if (!from || !to || (from[0] === to[0] && from[1] === to[1])) return;
      const team = unit.team === 'enemy' ? 'enemy' : 'friendly';
      const x1 = from[0] * SCALE;
      const y1 = from[1] * SCALE;
      const x2 = to[0] * SCALE;
      const y2 = to[1] * SCALE;
      const dx = x2 - x1;
      const dy = y2 - y1;
      const length = Math.hypot(dx, dy);
      if (length < 18) return;
      const ux = dx / length;
      const uy = dy / length;
      const endX = x2 - ux * 16;
      const endY = y2 - uy * 16;
      const bend = Math.min(26, length * 0.16);
      const midX = (x1 + endX) / 2 - uy * bend;
      const midY = (y1 + endY) / 2 + ux * bend;
      const path = svgEl('path', {
        d: 'M ' + x1 + ' ' + y1 + ' Q ' + midX + ' ' + midY + ' ' + endX + ' ' + endY,
        class: 'battle-move ' + team,
        'marker-end': 'url(#battle-arrow-' + team + '-' + guideId + ')'
      });
      svg.appendChild(path);
    });

    guide.units.forEach((unit) => {
      const position = unit.path[turnIndex];
      if (!position) return;
      const label = unit.label;
      const width = Math.max(38, Math.round(label.length * 5) + 14);
      const height = 20;
      const rx = unit.role === 'character' ? 10 : 5;
      const classes = ['battle-token', 'role-' + (unit.role || 'support')];
      if (unit.team === 'enemy') classes.push('team-enemy');
      const group = svgEl('g', {
        class: classes.join(' '),
        transform: 'translate(' + position[0] * SCALE + ' ' + position[1] * SCALE + ')'
      });
      const title = svgEl('title');
      title.textContent = label;
      group.appendChild(title);
      group.appendChild(svgEl('rect', { x: -width / 2, y: -height / 2, width, height, rx, class: 'battle-token-shape' }));
      const text = svgEl('text', { x: 0, y: 3.4 });
      text.textContent = label;
      group.appendChild(text);
      svg.appendChild(group);
    });
    return svg;
  };

  document.querySelectorAll('[data-battle]').forEach((shell) => {
    const guideId = shell.getAttribute('data-battle');
    const guide = GUIDES[guideId];
    if (!guide) return;
    const controls = shell.querySelector('.battle-controls');
    const map = shell.querySelector('.battle-map');
    const notes = shell.querySelector('.battle-notes');
    let active = 0;

    const render = () => {
      const turn = guide.turns[active];
      if (controls) {
        Array.from(controls.children).forEach((button, index) => button.setAttribute('aria-pressed', String(index === active)));
      }
      if (map) {
        map.replaceChildren(drawBoard(guide, active, guideId));
      }
      if (notes) {
        const title = el('h4', '', turn.title);
        const focus = el('p', 'battle-focus', turn.focus);
        const list = el('ul');
        turn.notes.forEach((note) => list.appendChild(el('li', '', note)));
        const legend = el('div', 'battle-legend');
        [
          ['character', 'Character / leader'],
          ['heavy', 'Heavy / hull'],
          ['scoring', 'Scoring / battleline'],
          ['support', 'Shooting / support'],
          ['enemy', 'Opponent'],
          ['move', 'Move / push']
        ].forEach(([type, text]) => {
          const item = el('span');
          item.appendChild(el('i', 'battle-swatch ' + type));
          item.appendChild(document.createTextNode(text));
          legend.appendChild(item);
        });
        notes.replaceChildren(title, focus, list, legend);
      }
    };

    if (controls) {
      guide.turns.forEach((turn, index) => {
        const button = el('button', 'battle-step', turn.label);
        button.type = 'button';
        button.setAttribute('aria-pressed', String(index === 0));
        button.addEventListener('click', () => {
          active = index;
          render();
        });
        controls.appendChild(button);
      });
    }
    render();
  });
})();

(() => {
  const data = window.WAHAPEDIA_DATA;
  if (!data) return;
  const wh40k = data.wh40k || {};
  const aos = data.aos || {};
  const rules = wh40k.rules || {};
  const units = wh40k.units || {};
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  const normalize = (value) => (value || '')
    .toLowerCase()
    .replace(/[’]/g, "'")
    .replace(/[–—]/g, '-')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
  const formatDate = (value) => {
    if (!value) return 'snapshot';
    const parts = value.split(' ')[0].split('-');
    if (parts.length !== 3) return value;
    return MONTHS[Number(parts[1]) - 1] + ' ' + Number(parts[2]) + ', ' + parts[0];
  };
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  };

  document.querySelectorAll('#competitive-40k .section-head, #competitive-aos .section-head').forEach((head) => {
    if (head.querySelector('.waha-sync')) return;
    const isAos = !!head.closest('#competitive-aos');
    const link = el('a', 'waha-sync');
    link.href = isAos ? 'https://wahapedia.ru/aos4/the-rules/data-export/' : 'https://wahapedia.ru/wh40k11ed/the-rules/data-export/';
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.appendChild(document.createTextNode('Rules synced from '));
    link.appendChild(el('strong', '', 'Wahapedia'));
    link.appendChild(document.createTextNode(' · '));
    const span = el('span', '', 'local snapshot');
    span.setAttribute('data-waha-sync', isAos ? 'aos' : 'wh40k');
    link.appendChild(span);
    head.appendChild(link);
  });

  document.querySelectorAll('[data-waha-sync]').forEach((node) => {
    const game = node.getAttribute('data-waha-sync') === 'aos' ? aos : wh40k;
    if (game.lastUpdate) node.textContent = formatDate(game.lastUpdate);
    const link = node.closest('.waha-sync');
    if (link && game.source) link.href = game.source;
  });

  const ruleTerms = wh40k.ruleTerms || {};
  const ruleTermLookup = new Map();
  Object.entries(ruleTerms).forEach(([term, key]) => ruleTermLookup.set(normalize(term), key));
  const resolveRuleKey = (term) => ruleTermLookup.get(normalize(term)) || (rules[term] ? term : null);

  const unitAliases = Object.entries(wh40k.unitAliases || {})
    .map(([term, key]) => ({ term, key }))
    .sort((a, b) => b.term.length - a.term.length);
  const findUnitKey = (text) => {
    const haystack = ' ' + normalize(text) + ' ';
    for (const alias of unitAliases) {
      if (haystack.includes(' ' + alias.term + ' ')) return alias.key;
    }
    return null;
  };
  const ruleAliases = Object.entries(ruleTerms)
    .map(([term, key]) => ({ term: normalize(term), label: term, key }))
    .filter((item) => item.term && rules[item.key])
    .sort((a, b) => b.term.length - a.term.length);
  const findRuleMatch = (text) => {
    const haystack = ' ' + normalize(text) + ' ';
    for (const alias of ruleAliases) {
      if (haystack.includes(' ' + alias.term + ' ')) return alias;
    }
    return null;
  };

  const factionAliases = Object.entries(aos.factionAliases || {})
    .map(([term, key]) => ({ term, key }))
    .sort((a, b) => b.term.length - a.term.length);
  const findFactionKey = (text) => {
    const haystack = ' ' + normalize(text) + ' ';
    for (const alias of factionAliases) {
      if (haystack.includes(' ' + alias.term + ' ')) return alias.key;
    }
    return null;
  };

  const tip = el('div');
  tip.id = 'waha-tooltip';
  tip.setAttribute('role', 'dialog');
  tip.setAttribute('aria-label', 'Rules reference');
  document.body.appendChild(tip);

  let activeTrigger = null;
  let pinned = false;
  let hideTimer = null;

  const keepOpen = () => {
    if (hideTimer) clearTimeout(hideTimer);
    hideTimer = null;
  };
  const scheduleHide = () => {
    if (pinned) return;
    keepOpen();
    hideTimer = setTimeout(() => hideTooltip(false), 180);
  };
  const positionTooltip = (trigger) => {
    if (!trigger) return;
    if (window.matchMedia('(max-width: 640px)').matches) {
      tip.style.left = '';
      tip.style.top = '';
      return;
    }
    const rect = trigger.getBoundingClientRect();
    const tipWidth = tip.offsetWidth;
    const tipHeight = tip.offsetHeight;
    const gap = 8;
    let left = rect.left + rect.width / 2 - tipWidth / 2;
    left = Math.max(12, Math.min(left, window.innerWidth - tipWidth - 12));
    let top = rect.bottom + gap;
    if (top + tipHeight > window.innerHeight - 12) top = rect.top - tipHeight - gap;
    if (top < 12) top = 12;
    tip.style.left = left + 'px';
    tip.style.top = top + 'px';
  };
  const hideTooltip = (force) => {
    if (pinned && !force) return;
    keepOpen();
    if (activeTrigger) activeTrigger.setAttribute('aria-expanded', 'false');
    tip.classList.remove('visible');
    activeTrigger = null;
    if (force) pinned = false;
  };
  const makeFooter = (updated, link, label) => {
    const foot = el('div', 'waha-foot');
    foot.appendChild(el('span', '', 'Wahapedia · synced ' + formatDate(updated)));
    if (link) {
      const anchor = el('a', '', label || 'Open on Wahapedia ↗');
      anchor.href = link;
      anchor.target = '_blank';
      anchor.rel = 'noopener noreferrer';
      foot.appendChild(anchor);
    }
    return foot;
  };
  const makeHead = (kindText) => {
    const head = el('div', 'waha-card-head');
    head.appendChild(el('span', 'waha-kind', kindText));
    const close = el('button', 'waha-close', '×');
    close.type = 'button';
    close.setAttribute('aria-label', 'Close rules card');
    close.addEventListener('click', () => hideTooltip(true));
    head.appendChild(close);
    return head;
  };

  const buildCard = (type, key, termLabel) => {
    const card = el('div', 'waha-card');
    if (type === 'rule') {
      const rule = rules[key];
      if (!rule) return null;
      const kind = rule.kind + (rule.faction ? ' · ' + rule.faction : '');
      card.appendChild(makeHead(kind));
      card.appendChild(el('h4', 'waha-title', rule.name));
      if (termLabel && normalize(termLabel) !== normalize(rule.name)) {
        card.appendChild(el('p', 'waha-subtitle', 'Looked up from “' + termLabel + '”'));
      }
      const chips = (rule.meta || []).slice(1);
      if (chips.length) {
        const chipRow = el('div', 'waha-chips');
        chips.forEach((chip) => chipRow.appendChild(el('span', 'waha-chip', chip)));
        card.appendChild(chipRow);
      }
      const content = el('div', 'waha-content');
      (rule.sections || []).forEach((section) => {
        const block = el('div', 'waha-section');
        if (section.label) block.appendChild(el('strong', '', section.label));
        block.appendChild(el('p', '', section.text));
        content.appendChild(block);
      });
      card.appendChild(content);
      card.appendChild(makeFooter(wh40k.lastUpdate, rule.link || wh40k.source));
      return card;
    }
    if (type === 'unit') {
      const unit = units[key];
      if (!unit) return null;
      card.appendChild(makeHead('Datasheet' + (unit.faction ? ' · ' + unit.faction : '')));
      card.appendChild(el('h4', 'waha-title', unit.name));
      const subtitle = [unit.role, unit.profiles > 1 ? unit.profiles + ' model profiles' : ''].filter(Boolean).join(' · ');
      if (subtitle) card.appendChild(el('p', 'waha-subtitle', subtitle));
      const content = el('div', 'waha-content');
      const stats = el('div', 'waha-stats');
      [['M', 'M'], ['T', 'T'], ['Sv', 'SV'], ['W', 'W'], ['Ld', 'LD'], ['OC', 'OC']].forEach(([field, label]) => {
        const stat = el('div', 'waha-stat');
        stat.appendChild(el('span', '', label));
        stat.appendChild(el('strong', '', (unit.stats && unit.stats[field]) || '—'));
        stats.appendChild(stat);
      });
      content.appendChild(stats);
      if (unit.costs && unit.costs.length) {
        const points = el('p', 'waha-points');
        points.appendChild(el('strong', '', 'Points: '));
        points.appendChild(document.createTextNode(unit.costs.slice(0, 4).map((cost) => cost.value + ' (' + cost.label + ')').join(' · ')));
        content.appendChild(points);
      }
      (unit.abilities || []).forEach((ability) => {
        const block = el('div', 'waha-section');
        block.appendChild(el('strong', '', ability.name));
        block.appendChild(el('p', '', ability.text));
        content.appendChild(block);
      });
      card.appendChild(content);
      card.appendChild(makeFooter(wh40k.lastUpdate, unit.link || wh40k.source));
      return card;
    }
    if (type === 'faction') {
      const faction = (aos.factions || {})[key];
      if (!faction) return null;
      card.appendChild(makeHead('Age of Sigmar faction'));
      card.appendChild(el('h4', 'waha-title', faction.name));
      const content = el('div', 'waha-content');
      const block = el('div', 'waha-section');
      block.appendChild(el('p', '', 'Open Wahapedia for faction rules, warscrolls and army organisation.'));
      content.appendChild(block);
      card.appendChild(content);
      card.appendChild(makeFooter(aos.lastUpdate, faction.link || aos.source));
      return card;
    }
    return null;
  };

  const showTooltip = (trigger, type, key, termLabel) => {
    const card = buildCard(type, key, termLabel);
    if (!card) return;
    keepOpen();
    if (activeTrigger && activeTrigger !== trigger) activeTrigger.setAttribute('aria-expanded', 'false');
    activeTrigger = trigger;
    trigger.setAttribute('aria-expanded', 'true');
    tip.replaceChildren(card);
    tip.classList.add('visible');
    positionTooltip(trigger);
  };

  const bindTrigger = (trigger, type, key, termLabel) => {
    trigger.setAttribute('aria-haspopup', 'dialog');
    trigger.setAttribute('aria-expanded', 'false');
    trigger.addEventListener('mouseenter', () => {
      if (!pinned) showTooltip(trigger, type, key, termLabel);
    });
    trigger.addEventListener('mouseleave', () => {
      if (!pinned) scheduleHide();
    });
    trigger.addEventListener('focus', () => {
      if (!pinned) showTooltip(trigger, type, key, termLabel);
    });
    trigger.addEventListener('blur', () => {
      if (!pinned) scheduleHide();
    });
    trigger.addEventListener('click', (event) => {
      event.preventDefault();
      event.stopPropagation();
      if (pinned && activeTrigger === trigger) {
        hideTooltip(true);
        return;
      }
      pinned = true;
      showTooltip(trigger, type, key, termLabel);
    });
    trigger.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        trigger.click();
      } else if (event.key === 'Escape') {
        hideTooltip(true);
      }
    });
  };

  tip.addEventListener('mouseenter', keepOpen);
  tip.addEventListener('mouseleave', () => {
    if (!pinned) scheduleHide();
  });
  document.addEventListener('click', (event) => {
    if (!tip.classList.contains('visible')) return;
    if (tip.contains(event.target)) return;
    if (activeTrigger && activeTrigger.contains(event.target)) return;
    hideTooltip(true);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || !tip.classList.contains('visible')) return;
    event.preventDefault();
    hideTooltip(true);
  });
  window.addEventListener('scroll', () => {
    if (!tip.classList.contains('visible')) return;
    if (pinned) positionTooltip(activeTrigger);
    else hideTooltip(true);
  }, { passive: true });
  window.addEventListener('resize', () => {
    if (tip.classList.contains('visible')) positionTooltip(activeTrigger);
  });

  document.querySelectorAll('[data-waha-rule]').forEach((trigger) => {
    const term = trigger.getAttribute('data-waha-rule');
    const key = resolveRuleKey(term);
    if (!key || !rules[key]) return;
    bindTrigger(trigger, 'rule', key, term);
  });

  document.querySelectorAll('.unit-chip').forEach((chip) => {
    let key = chip.getAttribute('data-waha-unit');
    const firstLabel = Array.from(chip.children).find((child) => child.tagName === 'SPAN' && !child.classList.contains('unit-cost') && !child.classList.contains('delta'));
    const chipText = firstLabel ? firstLabel.textContent : chip.textContent;
    if (!key || !units[key]) key = findUnitKey(chipText);
    if (key && units[key]) {
      chip.classList.add('waha-ref');
      chip.tabIndex = 0;
      chip.setAttribute('role', 'button');
      bindTrigger(chip, 'unit', key, chipText.trim());
      return;
    }
    const ruleMatch = findRuleMatch(chipText) || findRuleMatch(chip.textContent);
    if (!ruleMatch) return;
    chip.classList.add('waha-ref');
    chip.tabIndex = 0;
    chip.setAttribute('role', 'button');
    bindTrigger(chip, 'rule', ruleMatch.key, ruleMatch.label);
  });

  document.querySelectorAll('.meta-bar-row').forEach((row) => {
    const label = row.firstElementChild;
    if (!label) return;
    const key = findFactionKey(label.textContent);
    if (!key) return;
    label.classList.add('meta-faction-ref');
    label.tabIndex = 0;
    label.setAttribute('role', 'button');
    bindTrigger(label, 'faction', key, label.textContent.trim());
  });

  const termEntries = [];
  const seenTerms = new Set();
  Object.entries(ruleTerms).forEach(([term, key]) => {
    if (!term || seenTerms.has(term)) return;
    seenTerms.add(term);
    termEntries.push({ term, key, norm: normalize(term) });
  });
  termEntries.sort((a, b) => b.term.length - a.term.length);
  const escapeRegex = (value) => value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const termRegex = termEntries.length ? new RegExp('(' + termEntries.map((entry) => escapeRegex(entry.term)).join('|') + ')', 'gi') : null;
  const SKIP_SELECTOR = 'a, button, summary, code, pre, script, style, .unit-chip, .waha-term, .rule-strip, .waha-sync, .source-date, .playbook-title, .tag';
  const isWordChar = (character) => /[A-Za-z0-9]/.test(character || '');

  const wrapTermsInNode = (node, usedKeys) => {
    const text = node.nodeValue;
    if (!text || !termRegex) return;
    termRegex.lastIndex = 0;
    let match;
    let lastIndex = 0;
    const parts = [];
    let changed = false;
    while ((match = termRegex.exec(text))) {
      const raw = match[0];
      const start = match.index;
      const end = start + raw.length;
      if (isWordChar(text[start - 1]) || isWordChar(text[end])) continue;
      const key = ruleTermLookup.get(normalize(raw));
      if (!key || !rules[key] || usedKeys.has(key)) continue;
      usedKeys.add(key);
      changed = true;
      if (start > lastIndex) parts.push(document.createTextNode(text.slice(lastIndex, start)));
      const button = el('button', 'waha-term', raw);
      button.type = 'button';
      button.setAttribute('data-waha-rule', raw);
      bindTrigger(button, 'rule', key, raw);
      parts.push(button);
      lastIndex = end;
    }
    if (!changed) return;
    if (lastIndex < text.length) parts.push(document.createTextNode(text.slice(lastIndex)));
    const fragment = document.createDocumentFragment();
    parts.forEach((part) => fragment.appendChild(part));
    node.parentNode.replaceChild(fragment, node);
  };

  document.querySelectorAll('.playbook-card, .compare-table').forEach((container) => {
    const usedKeys = new Set();
    const walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        if (!node.nodeValue || !node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        const parent = node.parentElement;
        if (!parent || parent.closest(SKIP_SELECTOR)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach((node) => wrapTermsInNode(node, usedKeys));
  });
})();
