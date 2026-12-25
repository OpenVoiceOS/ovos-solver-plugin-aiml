"""A brain file on disk is always complete, also while it is written."""
import os
from unittest.mock import patch

import aiml.PatternMgr
import pytest

from ovos_solver_aiml_plugin import AimlBot

HELLO = """<aiml version="1.0">
<category><pattern>HELLO</pattern><template>Hi there!</template></category>
</aiml>"""


@pytest.fixture
def bot(tmp_path):
    (tmp_path / "en-us").mkdir()
    (tmp_path / "en-us" / "hello.aiml").write_text(HELLO)
    with patch.object(AimlBot, "XDG_PATH", str(tmp_path)):
        bot = AimlBot("en-us")
        bot.load_brain()
        yield bot


def test_brain_file_is_complete_during_a_save(bot):
    dump = aiml.PatternMgr.marshal.dump
    checks = []

    def dump_and_read(*args):
        dump(*args)
        # another process loads the brain at this moment
        reader = aiml.PatternMgr.PatternMgr()
        reader.restore(bot.brain_path)
        checks.append(reader.numTemplates())

    total = bot.kernel.numCategories()
    assert total == 1
    with patch.object(aiml.PatternMgr.marshal, "dump", dump_and_read):
        bot.shutdown()
    assert checks == [total] * 3


def test_save_leaves_only_the_brain_file(bot):
    assert sorted(os.listdir(os.path.dirname(bot.brain_path))) == ["bot_brain.brn", "hello.aiml"]


def test_failed_save_keeps_the_old_file(bot):
    before = open(bot.brain_path, "rb").read()
    with patch.object(aiml.PatternMgr.marshal, "dump", side_effect=OSError("disk full")):
        with pytest.raises(OSError):
            bot.shutdown()
    assert open(bot.brain_path, "rb").read() == before
    assert sorted(os.listdir(os.path.dirname(bot.brain_path))) == ["bot_brain.brn", "hello.aiml"]
