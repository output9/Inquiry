// Maps backend pipeline stage keys to the editorial language used in the UI.
export const STAGE_META = {
  queued:           { label: 'Queued',              verb: 'Waiting to begin' },
  crawling:         { label: 'Researching',         verb: 'Gathering sources' },
  drafting:         { label: 'Drafting',            verb: 'Writing the first draft' },
  reviewing:        { label: 'Reviewer',            verb: 'Checking evidence and structure' },
  disproving:       { label: 'Disprover',           verb: 'Trying to break the argument' },
  revising:         { label: 'Revision',            verb: 'Rewriting with feedback' },
  finalizing:       { label: 'Finalizing',          verb: 'Closing pass on the manuscript' },
  evaluating:       { label: 'Fact-check',          verb: 'Scoring citation accuracy' },
  generating_notes: { label: 'Notes',               verb: 'Preparing the summary' },
  complete:         { label: 'Complete',            verb: 'Manuscript ready' },
  error:            { label: 'Error',               verb: 'Something went wrong' },
}

// Which stages get a "pen" treatment and which color, for the marginalia rail.
export const STAGE_PEN = {
  reviewing: 'graphite',
  disproving: 'crimson',
  revising: 'verdigris',
  finalizing: 'verdigris',
  evaluating: 'gold',
}

export function stageMeta(stage) {
  return STAGE_META[stage] || { label: stage, verb: '' }
}
