# Order (user, 2026-11-25): video production, then media tools, then the conversation front, then the optional gates last.
PRS = [
    ("media-video", "media tools: ffmpeg, frames, join, trim and reframe"),
    ("media-sound", "media tools: speech timing and the sound mix"),
    ("media-pictures", "media tools: words on screen, cards and the shipped fonts"),
    ("kept-files", "keep a private copy of each upload for joins and frames"),
    ("story-split", "video production: story check, clip split and references"),
    ("story-plan", "video production: prompts, the plan and the sound plan"),
    ("plan-request", "plan_request: check the host's parameter sheet"),
    ("story-advice", "video production: advice and questions before any credits"),
    ("production-tools", "production tools: plan, clips, sound and the join"),
    ("production-cases", "production tests from live runs"),
    ("media-helpers", "media helper tools: upload, frames, join, reframe, words, trim, mix"),
    ("tool-notes", "tool notes and question sheets for the seven families"),
    ("media-edit-tools", "media edit tools: sound on video, colours, side by side, logo, card clip"),
    ("head-swap", "head swap for several people in one photo"),
    ("host-guidance", "host guidance in the API tool descriptions"),
    ("conversation-front", "plan_conversation: one front for every media request"),
    ("gates", "plan gates (off by default)"),
]
K = {slug: i + 1 for i, (slug, _) in enumerate(PRS)}
M = "mcp_magichour/"
FILES = {
    "pyproject.toml": K["media-video"],
    M + "media_tools.py": K["media-video"],
    "tests/test_media_frame.py": K["media-video"],
    "tests/test_joint_music_and_spelling.py": K["media-pictures"],
    M + "kept_files.py": K["kept-files"],
    "tests/test_kept_files.py": K["kept-files"],
    M + "openapi_server.py": K["kept-files"],
    M + "video_production.py": K["story-split"],
    "tests/test_video_production.py": K["story-split"],
    M + "voices.py": K["story-plan"],
    "tests/test_voice_pick.py": K["story-plan"],
    "tests/test_text_looks.py": K["story-plan"],
    "tests/test_release_gates.py": K["story-plan"],
    M + "plan_request.py": K["plan-request"],
    "tests/test_plan_request.py": K["plan-request"],
    M + "gates.py": K["gates"],
    M + "gates_docs.py": K["gates"],
    M + "mcp_errors.py": K["gates"],
    "tests/test_gates.py": K["gates"],
    M + "video_production_tool.py": K["production-tools"],
    "tests/test_video_production_tool.py": K["production-tools"],
    "tests/test_host_plan.py": K["production-cases"],
    "tests/test_audit_fixes.py": K["production-cases"],
    "tests/test_user_overrides.py": K["production-cases"],
    "tests/test_spoken_captions.py": K["production-cases"],
    M + "media_helpers_tool.py": K["media-helpers"],
    M + "tool_plan.py": K["tool-notes"],
    M + "question_sheets.json": K["tool-notes"],
    M + "tool_notes.json": K["tool-notes"],
    "tests/test_tool_plan.py": K["tool-notes"],
    M + "tool_media.py": K["media-edit-tools"],
    "tests/test_tool_media.py": K["media-edit-tools"],
    M + "conversation_front.py": K["conversation-front"],
    "tests/test_conversation_front.py": K["conversation-front"],
    "tests/test_live_review_fixes.py": K["conversation-front"],
    M + "openapi_policies.py": K["host-guidance"],
    "tests/test_parameter_documentation.py": K["host-guidance"],
    "tests/test_media_tools.py": K["media-sound"],
    "tests/test_fetched_media.py": K["media-helpers"],
    M + "tool_logging.py": K["production-tools"],
    "tests/test_tool_logging.py": K["production-tools"],
    "README.md": K["production-tools"],
    ".env.example": K["production-tools"],
}
for name in ["AbrilFatface", "Anton", "ArchivoBlack", "BebasNeue", "Bungee", "LilitaOne", "Pacifico"]:
    FILES[f"{M}fonts/{name}-OFL.txt"] = K["media-pictures"]
    FILES[f"{M}fonts/{name}-Regular.ttf"] = K["media-pictures"]
FILES[M + "fonts/PermanentMarker-LICENSE.txt"] = K["media-pictures"]
FILES[M + "fonts/PermanentMarker-Regular.ttf"] = K["media-pictures"]
for c in ["c1-continuous-30", "c10-perfume-two-people-four-seasons-20", "c2-events-14", "c3-ideas-15", "c4-walk-anyway-30",
          "c5-fragrance-30", "c6-four-seasons-20", "c7-two-people-four-seasons-20", "c8-through-the-door-12", "c9-door-then-beach-17"]:
    FILES[f"tests/fixtures/stories/{c}.json"] = K["story-split"]

UNITS = {}
def units(path, k, names):
    for n in names.split():
        UNITS[f"{path}::{n}"] = k

units(M + "media_tools.py", K["media-sound"], """mix_audio letters speech_spans Assign@400 _heard_in time_spoken _share_spans _sentences
    probe_seconds align_parts MUSIC_UNDER_SPEECH_DB SWELL_DB EFFECTS_UNDER_DB CUE_MAX_RAISE_DB TARGET_LUFS DUCK_RAMP DUCK_BRIDGE
    LIMIT_TRUE_PEAK VOICE_LEAD VOICE_LEAD_MIN VOICE_GAP VOICE_TEMPO_MAX HOLD_TAIL fit_parts hold_end merge_spans _inside _gain
    loudness loudness_between BED_FILTER BED_UNDER_VOICE_DB BED_MAX_RAISE_DB BED_MIN_RAISE_DB BED_MEASURE_GAIN_DB BED_PAUSE_MARGIN
    lift_bed add_sound""")
units(M + "media_tools.py", K["media-pictures"], """read_words check_words words_found have_captions FONTS FONT_DIR FONT_FILES LOOKS TITLE_LOOK
    load_font draw_card fit_picture picture_copy still_video _caption_png draw_words WORD_PLACES CORNERS SIZES word_style
    stack_lines draw_captions""")
units("tests/test_media_frame.py", K["media-sound"], "TicketTests")
units(M + "video_production.py", K["story-plan"], """ImportFrom@63 ImportFrom@64 VOICE_OVER_DEFAULT VOICE_OVER_MODES
    CLONER_CREDITS_PER_10_LETTERS MALE_WORDS ACCENTS _PLAIN _words pick_voice voice_over_mode SPOKEN_LABEL spoken_slots
    compose_prompt plan NARRATION_WORDS_PER_SECOND SPOKEN_WORDS_PER_SECOND SPOKEN_QUIET_SECONDS VOICE_WORDS_PER_SECOND
    Assign@706 plan_sound checklist rounds ENTERS _last_frame_people check_plan COLOUR_NAMES colour_name _letters check_outputs""")
units(M + "video_production.py", K["story-advice"], """HEX NAMED_HEX SOCIAL LATE_MUSIC SILENT NUMBER_WORDS Assign@900
    TIMED_ACTION FRAMING beat_framing beat_actions NOTES advise questions _held_after_reveal held_merges _beat_pictures
    apply_answers _renumber""")
units("tests/test_video_production.py", K["story-plan"], "SoundPlanTests PlanTests OutputCheckTests")
# The film advice's two helpers (moved out of the gates so the gates can go last): what the user's words name
units(M + "plan_request.py", K["story-advice"], "QUOTED SOUND LENGTH brief_items")
units("tests/test_kept_files.py", K["production-tools"], "OwnerCheckTests")
units(M + "tool_media.py", K["head-swap"], """HEAD_SWAP_WAIT_SECONDS _diff_score locate_face cut_box PAD padded unpadded
    _oval _own put_head_back _image_url _face_crop _detected_faces _head_ref MIN_FACE _who""")
units("tests/test_tool_media.py", K["head-swap"], "HeadSwapPhotoTests group_photo change_in FakeMagicHour SwapHeadsToolTests")

RANGES = []
S = M + "openapi_server.py"
LINES = [
    (S, "from .gates import MODE as GATES_MODE", K["gates"]),
    (S, "from . import kept_files", K["kept-files"]),
    (S, "from .media_helpers_tool import", K["media-helpers"]),
    (S, "from .plan_request import", K["plan-request"]),
    (S, "from .conversation_front import", K["conversation-front"]),
    (S, "from .tool_plan import", K["tool-notes"]),
    (S, "from .tool_media import", K["media-edit-tools"]),
    (S, "from .video_production_tool import FILMS_PATH", K["production-tools"]),
    (S, "GATES_INSTRUCTIONS = (", K["gates"]),
    (S, "GATES_INSTRUCTIONS if GATES_MODE", K["gates"]),
    (S, "if conversation_front_on():", K["conversation-front"]),
    (S, "register_conversation_front(mcp)", K["conversation-front"]),
    (S, "    else:", K["conversation-front"]),
    (S, "register_plan_request(mcp)", K["plan-request"]),
    (S, "register_tool_plan(mcp)", K["tool-notes"]),
    (S, "register_tool_media(mcp)", K["media-edit-tools"]),
    (S, "register_video_production(mcp)", K["production-tools"]),
    (S, "register_media_helpers(mcp)", K["media-helpers"]),
    (S, 'if GATES_MODE in ("warn", "refuse"):', K["gates"]),
    (S, "register_gates(mcp, GATES_MODE)", K["gates"]),
    (S, "kept_files.keep", K["kept-files"]),
    (S, "async def film_download", K["production-tools"]),
    (S, "Route(FILMS_PATH", K["production-tools"]),
]
# Before plan_conversation, plan_request is registered on its own (not under the else).
EDITS = [(S, K["plan-request"], K["conversation-front"] - 1, "        register_plan_request(mcp)\n", "    register_plan_request(mcp)\n")]

# Tests that need code from a later part.
for m in ["test_a_long_title_at_the_top_stays_inside_the_frame", "test_a_photo_card_fills_the_frame_with_a_blur_not_white",
          "test_two_lines_at_one_place_and_time_become_one_band"]:
    UNITS[f"tests/test_media_frame.py::FrameTests.{m}"] = K["media-pictures"]
UNITS["tests/test_media_frame.py::TicketTests.test_a_watermark_sits_in_its_corner_and_a_lower_third_on_the_left"] = K["media-pictures"]
UNITS["tests/test_release_gates.py::VoiceOverSwitch"] = K["story-advice"]
UNITS["tests/test_release_gates.py::STORY"] = K["story-advice"]
# A test module imports a name that a later part adds: leave the import out until then.
EDITS += [
    ("tests/test_kept_files.py", K["kept-files"], K["production-tools"] - 1, "from mcp_magichour import video_production_tool as vpt\n", ""),
    ("tests/test_video_production.py", K["story-split"], K["story-plan"] - 1, "    check_outputs,\n", ""),
    ("tests/test_video_production.py", K["story-split"], K["story-plan"] - 1, "    plan,\n", ""),
]
UNITS["tests/test_video_production.py::ChainTests"] = K["story-plan"]
UNITS["tests/test_video_production.py::ReferenceTests"] = K["story-plan"]
for m in "test_a_clip_that_hands_nothing_on_has_no_ending_rule test_a_clip_with_sound_never_makes_its_own_music test_a_pictured_person_who_enters_a_scene_brings_their_picture_not_the_last_frame test_a_pictured_product_in_four_places_is_four_clips_each_with_its_picture test_a_presenter_scene_longer_than_one_call_is_cut_and_the_first_part_ends_on_her test_a_sound_effect_is_made_by_its_clip test_the_other_rules_give_the_same_plans_as_before test_the_presenter_shots_stay_in_one_call_past_15_seconds ".split():
    UNITS[f"tests/test_video_production.py::PersonFirstTests.{m}"] = K["story-plan"]
for m in "test_a_file_uploaded_around_the_server_fails_clearly_and_spends_nothing test_a_new_clip_continues_from_the_users_clip test_a_voice_over_goes_on_the_users_own_clip test_a_voice_over_on_the_users_clip_warns_when_the_clip_may_have_speech test_an_upload_by_url_is_downloaded_then_kept test_an_upload_through_the_server_can_be_joined_and_framed test_speech_in_the_users_clip_is_never_lowered_unless_the_host_says_it_is_background test_the_production_join_takes_the_users_own_clip_by_file_path test_the_users_clip_is_cut_to_source_start_and_end test_the_users_picture_is_held_unchanged_for_its_seconds test_upload_needs_one_source_and_a_known_type ".split():
    UNITS[f"tests/test_video_production_tool.py::ProductionRunTests.{m}"] = K["media-helpers"]

# The head-swap tool is registered inside register_tool_media: it arrives with its code.
RANGES.append(("mcp_magichour/tool_media.py", 'name="swap_heads_in_photo"', 'name="put_pictures_side_by_side"', K["head-swap"], (-1, -2)))
