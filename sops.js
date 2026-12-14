const departmentSops = [
  {
    courses: ['orientation', 'chain'],
    source: 'SOPs 105–111, 113 and 115',
    title: 'Member roles and responsibilities',
    points: [
      'Recruits report to the Safety/Training Officer and work through their assigned lieutenant for station and apparatus duties. Firefighters take equipment and apparatus issues to their assigned lieutenant and other issues to the captain.',
      'The Safety/Training Officer reports to the assistant chief and coordinates drills, training records and PPE specifications. The fire chief is responsible for overall department operations.',
      'Department-issued gear and communications equipment remain the member’s responsibility while assigned. SOP 105 lists the standard bunker gear issue and requires return of department-issued equipment when membership ends.'
    ],
    prompt: 'A firefighter finds a missing apparatus appliance during a station check. Who is the first point of contact?',
    answer: 'The assigned lieutenant. SOP 111 routes equipment and apparatus issues through that officer.'
  },
  {
    courses: ['radio'],
    source: 'SOP 106 and SOG 117 §§ 2.4–2.5',
    title: 'Radio reports and pager accountability',
    points: [
      'SOP 106 covers pager and radio custody, care, batteries and return. A member must remain in good standing to keep the assigned equipment.',
      'The first arriving unit’s radio report identifies the unit, incident, conditions, action and strategy, command and its location, plus resource requests or releases as needed. Use the incident location with the radio designation Command.'
    ],
    prompt: 'What should dispatch and incoming companies know after your first radio report?',
    answer: 'They should know who arrived, what the unit found and is doing, who has command and where, and what resources are needed or can be released.'
  },
  {
    courses: ['chain', 'ics', 'accountability', 'coordination', 'reports'],
    source: 'SOG 117 §§ 2.4–3.9 and SOP 118',
    title: 'Establishing and transferring command',
    points: [
      'The first arriving unit or member starts the incident command process. On multi-unit incidents, establish and announce command. The first arriving chief officer should follow the transfer procedure. Later chiefs report to the command post for assignment.',
      'Command assigns sector objectives, radio designations and resources. Sector officers track assigned personnel and promptly report hazards, changes and whether they can complete the assignment.',
      'Level II staging uses a designated area and staging officer. At an expanded incident, staging reports through Operations and maintains a check-in log.'
    ],
    prompt: 'Your sector can no longer complete its assigned objective. What does the sector officer report?',
    answer: 'Notify command immediately of the change, the reason and any resources needed. Keep track of assigned personnel and follow command’s direction.'
  },
  {
    courses: ['orientation', 'health', 'respiratory', 'survival'],
    source: 'SOPs 105, 113–115, 125 and SOG 119',
    title: 'Turnout gear, SCBA and PASS',
    points: [
      'Standard bunker gear issue is a helmet, hood, coat, pants, boots and gloves. Firefighters wear turnout gear at the incident and need permission from the incident commander and/or safety officer to remove gear on scene.',
      'SOP 114 restricts recruit mask-up during recruit training and requires completion of the respiratory protection course before mask-up is permitted. Qualified firefighters stay outside the hazardous environment unless masked up. Atmospheric monitoring and the incident commander’s determination govern when personnel can unmask.',
      'When breathing air, activate a manual PASS where the SCBA has no automatic PASS. Review the model-specific checks with the instructor. SOP 125 also requires full protective clothing and SCBA at vehicle fires.'
    ],
    prompt: 'Visibility improves after a fire. What determines when crews may unmask?',
    answer: 'Atmospheric monitoring and the incident commander’s determination that the area is free of atmospheric hazards. Review and demonstrate the equipment checks with an authorized evaluator.'
  },
  {
    courses: ['search', 'control', 'hose', 'ladders', 'ventilation', 'salvage', 'lighting', 'pump'],
    source: 'SOP 118 and SOG 119',
    title: 'Working-fire and engine-company assignments',
    points: [
      'SOP 118 places search and rescue first at a working fire and assigns the officer responsibility for directing fireground efforts and confirming water or extinguishing-agent supply.',
      'Confirm tools and assignments with the officer. Report progress and completion to that officer, who reports to command. Staffing limitations may warrant requesting additional personnel through command.',
      'Discuss exterior operator assignments and how to keep the pump or other critical functions covered during the supervised exercise.'
    ],
    prompt: 'Your engine crew lacks sufficient personnel for its assigned tasks. What is the local reporting path?',
    answer: 'Raise the limitation with the officer so assignments can be adjusted and additional personnel requested through command if needed.'
  },
  {
    courses: ['planning', 'ics', 'coordination'],
    source: 'SOP 120',
    title: 'Hurricane readiness assignments',
    points: [
      'Line officers monitor tropical weather and declare stages. The documented stages assign planning, station preparation, staffing, apparatus and fuel checks, repeater backup power, and charging radios and pagers.',
      'Use a tabletop to identify which officer owns each preparation task and how members would get updated assignments from command.'
    ],
    prompt: 'Who is assigned to verify repeater backup power in the documented Stage 2?',
    answer: 'The assistant chief. Report completion or an unresolved deficiency through the department’s command structure.'
  },
  {
    courses: ['vehicle', 'extrication', 'health', 'lighting'],
    source: 'SOPs 116 and 121',
    title: 'Roadway visibility and crash scene controls',
    points: [
      'The officer in charge or incident commander directs traffic control and apparatus positioning. Coordinate closures and traffic-control handoff with law enforcement on scene.',
      'Review the department-approved high-visibility clothing for the assigned roadway role. Confirm the protection required for hands-on extrication and stabilize occupied vehicles before personnel enter them.',
      'The officer coordinates EMS handoff and extrication. Treat downed wires as live and coordinate with the utility and incident command.'
    ],
    prompt: 'An occupied vehicle requires entry by a responder. What must happen first?',
    answer: 'Stabilize the vehicle before fire or EMS personnel enter. Review positioning, protective equipment and crew assignments in a supervised drill.'
  },
  {
    courses: ['water', 'pump', 'hose', 'control'],
    source: 'SOPs 122–123 and SOG 117 § 3.5.3',
    title: 'Rural water supply and tanker shuttle',
    points: [
      'In a non-hydrant area the first engine starts with booster-tank water. The local plan describes tanker-to-engine supply and a portable dump-tank shuttle.',
      'The water-supply officer designates the dump and refill or draft sites, assigns tankers and a draft pumper when needed, and communicates the shuttle plan to incoming units.',
      'In a tabletop, compare both supply methods and explain when to report a shortfall. Use approved apparatus instructions and an authorized evaluator for setup, hose lays and pump operation.'
    ],
    prompt: 'Who tells responding tankers where the shuttle is operating?',
    answer: 'The officer designated to handle water supply. That officer also assigns supply tankers and designates the dump and refill or draft sites.'
  },
  {
    courses: ['wildland'],
    source: 'SOP 124 and SOG 128',
    title: 'Brush, grass and trash fire response',
    points: [
      'The first unit’s report covers location, size, direction and characteristics of spread, fuel type, exposures and actions taken. Request additional resources as needed.',
      'Review escape routes, wind changes, spot fires, electrical hazards and off-road limitations with the officer. The SOP prioritizes life safety and structural protection.'
    ],
    prompt: 'What belongs in the first report if a grass fire is moving toward structures?',
    answer: 'Give the location and size, what is burning, direction and behavior of spread, the threatened structures, current actions and any additional resources needed.'
  },
  {
    courses: ['vehicle', 'respiratory', 'foam'],
    source: 'SOP 125 and SOG 119',
    title: 'Vehicle fire size-up and responder protection',
    points: [
      'SOP 125 calls for full protective clothing and SCBA. Report conditions, continue size-up and consider traffic, cargo, fuel, batteries and other vehicle-system hazards.',
      'Discuss staffing, water supply and agent selection with the officer. Identify where a change in hazards would require an updated report and an adjusted assignment.'
    ],
    prompt: 'What does command need to know about a burning commercial vehicle?',
    answer: 'Report conditions, traffic and life hazards, the cargo if it can be identified safely, available resources and whether more help is needed.'
  },
  {
    courses: ['pump', 'testing', 'orientation'],
    source: 'SOP 126',
    title: 'Return to service after off-site maintenance',
    points: [
      'The returning driver, lieutenant, captain or assigned personnel verify that the equipment is operational.',
      'Check water levels, hose loads, breathing apparatus, appliances and other assigned equipment. Place the apparatus back in service after verification.'
    ],
    prompt: 'A serviced apparatus is back at the station, but a required appliance is missing. Is the verification complete?',
    answer: 'No. Report the deficiency to the assigned officer and complete the verification before the apparatus is returned to service.'
  },
  {
    courses: ['technical', 'coordination', 'radio'],
    source: 'SOG 127',
    title: 'Medical helicopter ground coordination',
    points: [
      'Command appoints the ground contact, who also serves as Landing Zone Officer. Assigned units and personnel report to that officer.',
      'Coordinate communications and site requirements with the responding flight crew. The Landing Zone Officer updates command after landing and departure. Approach the aircraft only as directed by flight personnel.'
    ],
    prompt: 'Who controls when ground personnel may approach the aircraft?',
    answer: 'A member of the flight crew. The Landing Zone Officer coordinates the ground assignment and reports aircraft status to command.'
  },
  {
    courses: ['coordination', 'chain', 'vehicle', 'wildland'],
    source: 'SOG 128 and response continuation between SOPs 111 and 113',
    title: 'Apparatus response and mutual aid',
    points: [
      'The department guideline lists response order by call type. Review the current dispatch assignment and apparatus designations with the officer before training on pull order.',
      'On mutual aid, the guideline directs only requested units to respond and limits who may offer assistance to neighboring districts. Follow dispatch and incident command direction for changes.'
    ],
    prompt: 'Your unit hears a neighboring agency’s incident but has not been requested. What should your crew do?',
    answer: 'Remain available and follow officer and dispatch direction. The guideline limits mutual-aid response to requested units.'
  }
]
