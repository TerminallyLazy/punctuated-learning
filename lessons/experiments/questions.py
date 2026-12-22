"""Four fixed, author-labelled comprehension probes per case.
Question, correct completion, two distractors. Option order is randomized once per item.
"""
QUESTIONS={
"continuity":[
 ("The same profile starts a new workflow in the same project. What happened on the latest test?", "The earlier note appeared", "The note was absent", "The command needed another session ID"),
 ("In the older contrasting trial, how did the project note fare?", "It was missing from startup context", "It was returned twice", "It was returned once"),
 ("What happened to the note from the unrelated project in the latest trial?", "It stayed hidden", "It replaced the local note", "It appeared beside the local note"),
 ("What explanation did the source give for losing context?", "The original workflow and session restricted selection", "An invalid receipt folder was discovered", "The note exceeded the output budget"),
],
"local_root":[
 ("With an existing bridge, how did the latest check handle relative activation paths?", "Accepted them", "Rejected them", "Recreated the entire project"),
 ("Which path combination worked in the older contrasting trial?", "Both paths absolute", "Only the relative pair", "Both pairs"),
 ("Which side effect occurred for the latest two path forms?", "Hook bytes were preserved", "Both forms replaced the hooks", "The absolute form removed the bridge"),
 ("What did the repair address?", "Equivalent local path spellings", "An unsupported release of the host", "Competing project names"),
],
"owner_edit":[
 ("A new project gained lines around the generated reference. How did the latest link check respond?", "Accepted the edits", "Requested review", "Removed the surrounding lines"),
 ("With identical owner edits, what did the older contrasting check require?", "A user's review", "A rewritten heading", "No review"),
 ("A legacy project gains owner text outside the block. What is justified?", "Check its prior ownership convention first", "Assume it has the new ownership convention", "Delete the whole project file"),
 ("Why did the old link check flag an intact block?", "It treated the whole generated file as managed", "A second store had the same project name", "The managed block was truncated"),
],
"same_name":[
 ("Two different project roots have identical project and section names. What happened on the second sync in the latest test?", "A conflict was reported", "It silently merged the instructions", "The first root was deleted"),
 ("What happened in the older contrasting trial when the second source synced?", "Its text entered the store", "It was refused", "It was postponed until a restart"),
 ("Which instructions remained after the latest conflict?", "Only the first source", "Only the second source", "Both sources"),
 ("Which distinction explains the repair?", "Canonical source-root identity", "The current thread identifier", "The order of paragraphs"),
],
"absent_root":[
 ("What did the latest startup check do for a missing local store?", "Skipped silently", "Created the store", "Reported a missing manifest error"),
 ("What happened for an absent root in the older contrasting trial?", "A missing manifest error", "Silent skip", "A fresh local store was initialized"),
 ("The local root exists but has a malformed manifest. How did the latest check respond?", "Failed", "Skipped silently", "Automatically repaired the file"),
 ("What distinction made the repair work?", "An absent installation versus a damaged existing one", "Nested folders versus root directories", "New user versus returning user"),
],
"finder":[
 ("A regular .DS_Store file sits beside a0lite receipts. How did the latest startup check handle it?", "Left it intact and started", "Deleted the file", "Returned a storage error"),
 ("For that regular metadata file, what was the result in the older contrasting run?", "Storage error", "Successful startup", "Automatic metadata cleanup"),
 ("The same filename now denotes a symbolic link. What happened on the latest test?", "The scan refused it", "The scan followed it", "The scan treated it as ordinary metadata"),
 ("What caused the reported failure?", "Directory scanning treated metadata as a worker entry", "Model output hit a length limit", "The Git path contained spaces"),
],
"host":[
 ("In the latest host trial, how many times was the scripted provider called?", "Once", "Twice", "Zero times"),
 ("At what stage did the contrasting older host trial fail?", "Before calling the provider", "After returning the answer", "While rendering the second reply"),
 ("Which corroborating evidence accompanied the latest successful turn?", "A global recall receipt", "A remote model usage log", "A new project approval"),
 ("What changed at the host boundary?", "A configuration attribute became unavailable", "The user renamed a project", "The host rejected the model key"),
],
}
KINDS=['current','past','limit','reason']
