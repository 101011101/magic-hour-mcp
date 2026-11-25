"""PR descriptions for the stack. python3 bodies.py OUT_DIR [numbers.json | upstream]: writes NN.md.
numbers.json: the fork PR numbers fill the links. upstream: links name the branches, and each part is based on main
(upstream squash-merges, so a part is rebased onto main after the part before it is merged)."""
import json, sys
from pathlib import Path

N = 17
UPSTREAM_TESTS = 88
TESTS = [94, 114, 127, 135, 142, 192, 260, 265, 320, 395, 414, 451, 469, 479, 480, 515, 529]
TOOLS = [53, 53, 53, 53, 53, 53, 54, 54, 58, 58, 66, 66, 71, 72, 72, 72, 72]   # on 39f6363 (53 tools)
BASE_TOOLS = 53
UPSTREAM_MAIN_TOOLS = 55

# Order (user, 2026-11-25): video production, then media tools, then the conversation front, then the optional gates last.
ORDER = ["media-video", "media-sound", "media-pictures", "kept-files", "story-split", "story-plan", "plan-request", "story-advice",
         "production-tools", "production-cases", "media-helpers", "tool-notes", "media-edit-tools", "head-swap", "host-guidance",
         "conversation-front", "gates"]
K = {s: i + 1 for i, s in enumerate(ORDER)}
GROUPS = [("Video production", 1, 10, "the server plans, makes and joins a whole film from one request."),
          ("Media tools", 11, 15, "single edits the host can call on their own, and clearer descriptions on existing tools."),
          ("Conversation", 16, 16, "one entry point for every media request. It asks the user's open questions in one batch."),
          ("Optional", 17, 17, "approval gates before credits are spent. Off by default. No other part needs them.")]

PARTS = [   # in build order; sorted by ORDER below
    dict(slug="media-video", title="helpers for video files (probe, frames, join, trim, reframe)", fits=f"the video file steps that the film tools (Part {K['production-tools']}) and the media tools (Parts {K['media-helpers']} and {K['media-edit-tools']}) use.",
         adds=[
             "`media_tools.py`: the video file work this server does itself: probe (length, size, sound), first and last frame, "
             "join with hard cuts (each clip fitted to one size, each with a sound track), trim, reframe (crop, or fill over a blur), "
             "fit length, smooth cuts, store a finished film.",
             "ffmpeg comes from the PATH, else from the `imageio-ffmpeg` package. Upstream CI has no ffmpeg on the PATH, so the tests use the package's ffmpeg.",
             f"`pyproject.toml`: adds `imageio-ffmpeg` and `pillow`. Package data lists the JSON files and fonts that Parts {K['media-pictures']} and {K['tool-notes']} add.",
             f"No tool uses this code yet. Parts {K['production-tools']}, {K['media-helpers']} and {K['media-edit-tools']} add the tools.",
         ],
         size="316 lines of code and 58 lines of tests. It is the base that every later part uses.",
         deploy=[
             "New dependencies: `imageio-ffmpeg` (it ships an ffmpeg binary) and `pillow`.",
             "`store()`: with `BLOB_READ_WRITE_TOKEN`, a finished film goes to Vercel Blob under `films/` (a public link with a random name). "
             f"Without it, the film goes to a local folder that Part {K['production-tools']} serves at `/films/<name>`.",
         ]),
    dict(slug="media-sound", title="helpers for sound (mix, speech timing, loudness)", fits=f"the sound steps that the film tools (Part {K['production-tools']}) use.",
         adds=[
             "`media_tools.py`: join and mix sound files, find where speech is heard, give caption times for spoken lines, "
             "find each script part in a narration with no speech-to-text model, fit a narration into a film without cutting a word, "
             "hold the last frame, measure loudness (LUFS), lift the background under spoken lines, and mix three layers to one target loudness.",
             "No tool uses this code yet.",
         ],
         size="447 lines of code and 208 lines of tests (20 tests on generated tones and silence).",
         deploy=[]),
    dict(slug="media-pictures", title="exact text on pictures and video, title cards", fits=f"the exact words and title cards that the film tools (Part {K['production-tools']}) and `add_words_to_media` (Part {K['media-helpers']}) use.",
         adds=[
             "`media_tools.py`: flat cards, exact words on a picture or a video (place, time, size, look), lines at one place stacked into one band, "
             "a picture fitted into a frame without a crop, a picture held as a still video, and a words check by tesseract when the server has it.",
             "`mcp_magichour/fonts/`: 8 display fonts with their licences (OFL; Permanent Marker: Apache 2.0).",
             "No tool uses this code yet.",
         ],
         size="277 lines of code and 149 lines of tests. 855 of the 1,281 lines are font licence text.",
         deploy=["Optional: `tesseract` on the PATH turns on the words check. Without it, the check returns None and the words are checked by eye."]),
    dict(slug="kept-files", title="keep a copy of each upload for 7 days", fits=f"the film tools (Part {K['production-tools']}) and the media tools (Part {K['media-helpers']}) read the user's own clips from these copies.",
         adds=[
             "`kept_files.py`: Magic Hour uploads are write-only, so this server keeps its own copy of each file it uploads, keyed by the `file_path` Magic Hour gives. "
             "Joins, trims and frames of a user's clip read this copy.",
             "A copy is read only for the account that uploaded it (the `file_path` names the account). A copy is deleted 7 days after the upload.",
             "`openapi_server.py`: the upload step keeps a copy (one line).",
         ],
         size="131 lines of code and 106 lines of tests.",
         deploy=[
             "`KEPT_BLOB_READ_WRITE_TOKEN`: a private Vercel Blob store for the copies. Never the public store of finished films.",
             "Without it, the copies go to a local folder (`MAGIC_HOUR_KEPT_DIR`, default `<tmp>/magic-hour-kept`). On a host with more than one instance, set the token.",
         ]),
    dict(slug="story-split", title="film plan, step 1: story format and clip split", fits=f"step 1 of the film plan that `plan_video_production` (Part {K['production-tools']}) returns.",
         adds=[
             "`video_production.py`, part 1 of 3: the story format (beats, subjects), its check, and the split of beats into clips "
             "(a clip is at most 15 s; 30 s with a pictured person). At most one reference per clip.",
             "`tests/fixtures/stories/`: 10 made-up stories as JSON (text only, no media).",
             "Pure code: no network, no model, no credits. No tool uses it yet.",
         ],
         size="398 lines of code and 115 lines of tests. 842 lines are the story fixtures.",
         deploy=[]),
    dict(slug="story-plan", title="film plan, step 2: calls, prompts, sound, checks", fits="step 2 of the film plan.",
         adds=[
             "`video_production.py`, part 2 of 3: the ordered calls of a plan, one prose prompt per clip from the story's own words, "
             "the time slot of each spoken line, the sound plan (one narration, one music track, drawn captions), the checklist of the finished film, "
             "rounds of clips that can be made together, and the checks on a plan and on the returned files.",
             "`voices.py`: Magic Hour's preset voices with their tags (gender, age, style), and the voice pick for a narrator.",
             "Pure code. No tool uses it yet.",
         ],
         size="524 lines of code and 334 lines of voice table (data). 476 lines of tests.",
         deploy=["`MAGIC_HOUR_VOICE_OVER`: `cloner` (default, the voice cloner reads the narration) or `video`."]),
    dict(slug="plan-request", title="`plan_request` tool: checks the film request", fits="the first tool: it checks the film request before any credits are spent.",
         adds=[
             "`plan_request.py`: the `plan_request` tool. The host fills one row per parameter (value and source). "
             "The code keeps a value only when the user gave it or it follows from the user's words, and asks a fixed question for each value that is missing.",
             "No model, no network, no credits.",
             f"`openapi_server.py`: registers the tool. Part {K['conversation-front']} puts `plan_conversation` in its place by default.",
         ],
         size="444 lines of code and 742 lines of tests (68 tests).",
         deploy=["`MAGIC_HOUR_QUESTION_ROUNDS`: the most batches of questions per conversation (trial switch). Unset: three questions a call, no limit on rounds."]),
    dict(slug="gates", title="approval gates before credits are spent (off by default)", fits="five gate tools, and a check on the tools that spend credits.",
         adds=[
             "`gates.py`, `gates_docs.py`: five gate tools (start_request, classify_request, submit_plan, review_plan, final_check) "
             "and a middleware on the tools that spend credits: in `refuse` mode they need an approved plan token; in `warn` mode they run and say the gates were skipped.",
             f"They read `brief_items` and `NOTES` from Part {K['story-advice']}.",
             "`mcp_errors.py`: the gate refusal is shown as a tool error.",
             "`openapi_server.py`: registers the gates when the switch is on.",
         ],
         size="346 lines of code and 212 lines of tests.",
         deploy=[
             "`MAGIC_HOUR_GATES`: `off` (default, no gate tools), `warn` or `refuse`.",
             "The tokens are kept in the process's memory: the gates need one server process.",
         ]),
    dict(slug="story-advice", title="film plan, step 3: warnings and questions", fits="step 3 of the film plan: what the host is told before any credits are spent.",
         adds=[
             "`video_production.py`, part 3 of 3: warnings on a plan (they change nothing; the host decides), "
             "the questions a plan must answer before it is made (each a known risk with a known better way, with stable ids), "
             "and the story changed the way the chosen answers say.",
             "`plan_request.py`: `brief_items`, what the user's words name that the film must carry (quoted words, length, shape, sound). `video_production.py`: `NOTES`, the measured note on each tool and model. The advice reads both.",
             "Pure code. No tool uses it yet.",
         ],
         size="560 lines of code and 63 lines of tests.",
         deploy=[]),
    dict(slug="production-tools", title="film tools: plan, clips, sound, join", fits=f"the tools that make the film from the plan of Parts {K['story-split']}, {K['story-plan']} and {K['story-advice']}.",
         adds=[
             "`video_production_tool.py`: `plan_video_production` (read-only), `create_production_clip` and `create_production_sound` (spend credits), "
             "`join_production_clips` (joins the clips in story order and adds the sound and the captions).",
             "The server keeps no state: the plan travels as `production`, a packed copy of the story that the host passes back.",
             "`openapi_server.py`: registers the tools and serves finished films at `/films/<name>`.",
            "`tool_logging.py` (upstream file): the tool-call log also redacts any value that starts with `http://`, `https://` or `api-assets/`, "
            "and the keys `request`, `original`, `story`, `text` and `words`. The new tools name their links `media`, `video` or `made`.",
            "`README.md` and `.env.example`: the Blob stores, the public URL and the narration check.",
         ],
         size=f"1061 lines of code and 818 lines of tests. The whole-plan cases are in Part {K['production-cases']} to keep this part shorter.",
         deploy=[
             "Optional: `MAGIC_HOUR_TRANSCRIBE_CHECK=on` with `OPENAI_API_KEY` turns on a Whisper check of what a narration says. The narration audio then goes to OpenAI. Off by default.",
             "With `BLOB_READ_WRITE_TOKEN`, the local copy of a joined film is removed after the upload. Without it, the film stays in `MAGIC_HOUR_FILMS_DIR` and is served from there.",
             "`MAGIC_HOUR_FILMS_DIR` and `MAGIC_HOUR_MCP_PUBLIC_URL` set where local films are kept and the address they are served at.",
         ]),
    dict(slug="production-cases", title="whole-film test cases", fits="tests only, for the whole film plan.",
         adds=[
             "Tests only: whole plans from host-written stories, user overrides, spoken captions, and fixes found in review.",
             "No code change.",
         ],
         size=f"838 lines of tests (75 tests). Kept apart from Part {K['production-tools']} so the code there is easier to read.",
         deploy=[]),
    dict(slug="media-helpers", title="8 general tools (upload, frames, join, trim, text, mix)", fits="general tools the host can call on their own. They reuse the file, sound and words steps of Parts 1 to 3.",
         adds=[
             "`media_helpers_tool.py`: `upload_media`, `get_first_frame`, `get_last_frame`, `join_videos`, `trim_media`, `reframe_media`, "
             "`add_words_to_media`, `mix_audio`. They decide nothing; the host chooses when to use them.",
             "A video is named by a Magic Hour project id, a URL, or a `file_path` from `upload_media`.",
         ],
         size="418 lines of code and 271 lines of tests.",
         deploy=[]),
    dict(slug="tool-notes", title="tool notes and question sheets (off by default)", fits=f"the question sheets and the tool notes. Part {K['conversation-front']} reads the same data.",
         adds=[
             "`tool_plan.py`: `plan_tool_call`, the tool-management planner. The host fills a question sheet from the user's words; "
             "the code returns the open questions (one batch) or the plan with the notes for each tool it names.",
             "`question_sheets.json`: one sheet per tool family. `tool_notes.json`: a note per tool and model.",
             "Kept apart from the film code: it imports nothing from `plan_request`, `video_production`, `video_production_tool` or `gates` (a test checks this).",
         ],
         size="227 lines of code and 287 lines of tests. 1,907 of the 2,423 lines are the two JSON data files.",
         deploy=[f"`MAGIC_HOUR_TOOL_PLAN=on` registers `plan_tool_call`. The default leaves it out. Part {K['conversation-front']} reads the same data files."]),
    dict(slug="media-edit-tools", title="5 edit tools (side by side, overlay, card, sound, colour)", fits="edit tools for jobs no existing tool does.",
         adds=[
             "`tool_media.py`: `put_pictures_side_by_side`, `put_picture_on_video`, `make_card_clip`, `add_sound_to_video`, `adjust_colours`: jobs no existing tool does.",
             "It reuses `media_tools` and `media_helpers_tool` unchanged.",
         ],
         size="370 lines of code and 210 lines of tests.",
         deploy=[f"The tools are on by default. They are left out only when `MAGIC_HOUR_CONVERSATION=off` (Part {K['conversation-front']}) and `MAGIC_HOUR_TOOL_PLAN` is not on."]),
    dict(slug="head-swap", title="`swap_heads_in_photo` for several people", fits="a head swap for several people in one photo.",
         adds=[
             "`tool_media.py`: `swap_heads_in_photo`. Several people in one photo, each with their own new head: "
             "find the faces, cut a box round each person, run Magic Hour's head swap on each box, and put each new head back under an oval mask.",
         ],
         size="289 lines of code and 203 lines of tests.",
         deploy=[]),
    dict(slug="conversation-front", title="`plan_conversation`: one entry point for all media requests", fits=f"`plan_conversation` takes the place of `plan_request` (Part {K['plan-request']}) by default.",
         adds=[
             "`conversation_front.py`: `plan_conversation`, one call for each request to make or change media. "
             "It picks one of 8 families, fills that family's sheet from the user's words and files, applies the defaults, "
             "asks what is still open in one batch, and returns the plan.",
             "Each attached file with a `file_path` is read by code (length, size, sound), so a trim uses exact seconds.",
             "`openapi_server.py`: `plan_conversation` takes the place of `plan_request`.",
         ],
         size="437 lines of code and 379 lines of tests.",
         deploy=["`MAGIC_HOUR_CONVERSATION=off` brings back `plan_request` and leaves out `plan_conversation`."]),
    dict(slug="host-guidance", title="clearer descriptions on existing tools", fits="the descriptions of Magic Hour's existing tools point the host to the right tool.",
         adds=[
             "`openapi_policies.py`: tool description changes on upstream tools, each from a test result: "
             "lip sync and talking photo length, `replace_character_in_video` against `swap_face_in_video`, what a face swap keeps, "
             "which image edit model follows `aspect_ratio`, exact words through `add_words_to_media`, and the voice pick for `ai-voice-generator`.",
             "A video with a purpose beyond one action goes to `plan_video_production`.",
         ],
         size="48 lines changed in the descriptions and 13 lines of tests.",
         deploy=[]),
]
PARTS.sort(key=lambda p: K[p["slug"]])
assert len(PARTS) == N and [p["slug"] for p in PARTS] == ORDER


def branch(k): return f"pr/{k:02d}-{PARTS[k - 1]['slug']}"


def group(k):
    return next((i + 1, g) for i, g in enumerate(GROUPS) if g[1] <= k <= g[2])


def title(k):
    return f"[{k}/{N}] {group(k)[1][0]}: {PARTS[k - 1]['title']}"


def body(k, nums, upstream=False):
    p = PARTS[k - 1]
    ref = lambda j: f"#{nums[str(j)]}" if nums.get(str(j)) else f"`{branch(j)}`"
    base = "`main`" if k == 1 else ref(k - 1)
    new_tests = TESTS[k - 1] - (TESTS[k - 2] if k > 1 else UPSTREAM_TESTS)
    shift = UPSTREAM_MAIN_TOOLS - BASE_TOOLS if upstream else 0   # upstream main 7f7edfb has 55 tools (credit checkout, #230-#234)
    T = [n + shift for n in TOOLS]
    tools = T[k - 1] - (T[k - 2] if k > 1 else BASE_TOOLS + shift)
    tool_line = f"The server starts. Tools: {T[k - 2] if k > 1 else BASE_TOOLS + shift} → {T[k - 1]}." if tools or k in (16,) else f"The server starts. Tools: {T[k - 1]} (no change)."
    if k == 16: tool_line = f"The server starts. Tools: {T[15]} (`plan_conversation` in, `plan_request` out by default)."
    if upstream:
        base = "`main`" if k == 1 else f"`main`, after Part {k - 1} is merged"
    gi, (gname, ga, gb, gwhat) = group(k)
    span = f"Part {ga}" if ga == gb else f"Parts {ga}–{gb}"
    lines = [f"Part {k} of {N} of the video production stack. Base: {base}. Merge the parts in order.", "",
             f"**Where this fits**: group {gi} of {len(GROUPS)}, {gname.lower()} ({span}): {gwhat} This part: {p['fits']}", ""]
    if k == 1:
        lines += ["**The stack**: video production on this server, in 4 groups. Each part passes upstream's CI steps alone.", ""]
        for name, a, b, what in GROUPS:
            lines += [f"- **{name}** ({f'Part {a}' if a == b else f'Parts {a}–{b}'}): {what}"]
            lines += [f"  {j}. {ref(j)} {PARTS[j - 1]['title']}" for j in range(a, b + 1)]
        lines += ["", f"Parts 1 to 3, 5, 6 and {K['story-advice']} add code that no tool uses yet. Part 4 changes the upload step. "
                      f"The tools arrive in Parts {K['plan-request']}, {K['production-tools']}, {K['media-helpers']} to {K['head-swap']}, "
                      f"{K['conversation-front']} and {K['gates']}.", ""]
    lines += ["**What it adds**"] + [f"- {a}" for a in p["adds"]] + ["", f"**Size**: {p['size']}", ""]
    lines += ["**Validation**",
              f"- Upstream CI steps on this branch alone (Python 3.12, web build present): `unittest discover -s tests`: {TESTS[k - 1]} tests OK, {new_tests} new. "
              "`unittest discover -s scripts`: OK. The Test check on this PR runs the same steps.",
              f"- {tool_line}",
              "- No code on this branch uses a name that a later part adds (pyflakes and an import check on each branch).",
              *(["- The 24 recorded films of the approved benchmark runs, joined again on this tree from their recorded clips, have the same decoded picture and sound as before the fixes in this stack. "
                 "The 726 recorded planner calls give the same answers."] if k == N else []), ""]
    if p["deploy"]:
        lines += ["**Deploy**"] + [f"- {d}" for d in p["deploy"]] + [""]
    lines += ["🤖 Generated with [Claude Code](https://claude.com/claude-code)", "",
              "https://claude.ai/code/session_01VQvpuQcDLfCt5kCFrdCjM2"]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    upstream = len(sys.argv) > 2 and sys.argv[2] == "upstream"
    nums = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 and not upstream else {}
    for k in range(1, N + 1):
        (out / f"{k:02d}.md").write_text(body(k, nums, upstream))
        (out / f"{k:02d}.title").write_text(title(k))
        (out / f"{k:02d}.branch").write_text(branch(k))
