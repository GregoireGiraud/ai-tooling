def is_agent_implementation_note:
  (.body // "") | startswith("**[Agent implementation note]**");

def review_notes:
  [.notes[]? | select(.system == false) | {
    note_id: (.id | tostring),
    author: .author.username,
    origin: (if is_agent_implementation_note then "agent_implementation_note" else "review_feedback" end),
    resolvable: (.resolvable // false),
    resolved: (.resolved // false),
    path: (.position.new_path // .position.old_path // null),
    line: (.position.new_line // .position.old_line // null),
    body
  }];

def location:
  ([.notes[]? | select(.system == false)
    | {path: (.position.new_path // .position.old_path // null),
       line: (.position.new_line // .position.old_line // null)}
    | select(.path != null or .line != null)] | first)
  // {path: null, line: null};

def discussion:
  location as $location
  | {discussion_id: .id, individual_note, path: $location.path,
     line: $location.line, notes: review_notes};

[.[] | discussion] as $discussions
| {
    unresolved_discussions: [$discussions[]
      | select(.individual_note == false)
      | select(any(.notes[]; .origin == "review_feedback"))
      | select(any(.notes[]; .resolvable and (.resolved == false)))],
    resolved_discussions: [$discussions[]
      | select(.individual_note == false)
      | select(any(.notes[]; .origin == "review_feedback"))
      | select(any(.notes[]; .resolvable))
      | select(all(.notes[] | select(.resolvable); .resolved))],
    resolved_agent_reply_discussions: [$discussions[]
      | select(.individual_note == false)
      | select(any(.notes[]; .origin == "agent_implementation_note"))
      | select(any(.notes[]; .origin == "review_feedback"))
      | select(any(.notes[]; .resolvable))
      | select(all(.notes[] | select(.resolvable); .resolved))],
    non_threaded_notes: [$discussions[]
      | select(.individual_note == true)
      | . as $discussion | .notes[]
      | select(.origin == "review_feedback")
      | {discussion_id: $discussion.discussion_id, note_id, author, origin, body}],
    all_feedback_discussions: [$discussions[]
      | select(any(.notes[]; .origin == "review_feedback"))],
    agent_implementation_notes: [$discussions[]
      | . as $discussion | .notes[]
      | select(.origin == "agent_implementation_note")
      | {discussion_id: $discussion.discussion_id,
         path: $discussion.path, line: $discussion.line,
         note_id, author, origin, body}]
  }
