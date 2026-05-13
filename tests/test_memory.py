"""记忆层测试"""
from unittest.mock import patch, MagicMock
from memory.conversation import ConversationMemory


class TestConversationMemory:
    def test_add_and_get_messages(self):
        mem = ConversationMemory()
        mem.add_message({"role": "user", "content": "hello"})
        mem.add_message({"role": "assistant", "content": "hi"})
        messages = mem.get_messages()
        assert len(messages) == 2
        assert messages[0]["role"] == "user"
        assert messages[1]["role"] == "assistant"

    def test_turn_count(self):
        mem = ConversationMemory()
        mem.add_message({"role": "user", "content": "q1"})
        mem.add_message({"role": "assistant", "content": "a1"})
        mem.add_message({"role": "user", "content": "q2"})
        assert mem.turn_count == 2

    def test_clear(self):
        mem = ConversationMemory()
        mem.add_message({"role": "user", "content": "test"})
        mem.clear()
        assert mem.get_messages() == []
        assert mem.turn_count == 0

    def test_profile_callback_registered(self):
        mem = ConversationMemory()
        callback = MagicMock()
        mem.set_profile_update_callback(callback)
        assert mem._profile_update_callback is callback

    @patch("memory.conversation.ConversationSummarizer")
    def test_summarize_triggers_at_threshold(self, mock_summarizer_cls):
        mock_summarizer = MagicMock()
        mock_summarizer.should_summarize.return_value = False
        mock_summarizer.get_summary.return_value = ""
        mock_summarizer_cls.return_value = mock_summarizer

        mem = ConversationMemory()
        for i in range(9):
            mem.add_message({"role": "user", "content": f"msg {i}"})
            mem.add_message({"role": "assistant", "content": f"reply {i}"})

        mock_summarizer.should_summarize.return_value = True
        mock_summarizer.summarize.return_value = ("summary", [])

        mem.add_message({"role": "user", "content": "trigger"})
        mock_summarizer.summarize.assert_called_once()

    @patch("memory.conversation.ConversationSummarizer")
    def test_profile_callback_called_on_summarize(self, mock_summarizer_cls):
        mock_summarizer = MagicMock()
        mock_summarizer.should_summarize.return_value = True
        mock_summarizer.summarize.return_value = ("summary", [])
        mock_summarizer.get_summary.return_value = ""
        mock_summarizer_cls.return_value = mock_summarizer

        callback = MagicMock()
        mem = ConversationMemory()
        mem.set_profile_update_callback(callback)

        mem.add_message({"role": "user", "content": "test"})
        callback.assert_called_once()

    def test_get_summary_empty(self):
        mem = ConversationMemory()
        assert mem.get_summary() == ""


class TestUserProfileGetLabels:
    @patch("memory.user_profile.get_cursor")
    def test_get_labels_from_db(self, mock_get_cursor):
        cursor = MagicMock()
        cursor.fetchall.return_value = [
            {"key_name": "exchange_preference", "label": "结汇偏好"},
            {"key_name": "platforms", "label": "电商平台"},
        ]
        ctx = MagicMock()
        ctx.__enter__ = MagicMock(return_value=cursor)
        ctx.__exit__ = MagicMock(return_value=False)
        mock_get_cursor.return_value = ctx

        from memory.user_profile import UserProfile
        profile = UserProfile()
        labels = profile.get_labels()
        assert len(labels) == 2
        assert labels[0]["key"] == "exchange_preference"
        assert labels[0]["label"] == "结汇偏好"

    @patch("memory.user_profile.get_cursor")
    def test_get_labels_fallback_to_defaults(self, mock_get_cursor):
        cursor = MagicMock()
        cursor.fetchall.return_value = []
        ctx = MagicMock()
        ctx.__enter__ = MagicMock(return_value=cursor)
        ctx.__exit__ = MagicMock(return_value=False)
        mock_get_cursor.return_value = ctx

        from memory.user_profile import UserProfile, PROFILE_FIELDS
        profile = UserProfile()
        labels = profile.get_labels()
        assert len(labels) == len(PROFILE_FIELDS)

    @patch("memory.user_profile.get_cursor")
    def test_get_values(self, mock_get_cursor):
        cursor = MagicMock()
        cursor.fetchall.return_value = [
            {"key_name": "exchange_preference", "value": "conservative"},
        ]
        ctx = MagicMock()
        ctx.__enter__ = MagicMock(return_value=cursor)
        ctx.__exit__ = MagicMock(return_value=False)
        mock_get_cursor.return_value = ctx

        from memory.user_profile import UserProfile
        profile = UserProfile()
        values = profile.get_values(["exchange_preference"])
        assert values == {"exchange_preference": "conservative"}


class TestUserProfileApplyUpdates:
    @patch("memory.user_profile.get_cursor")
    def test_apply_updates_valid_json(self, mock_get_cursor):
        cursor = MagicMock()
        cursor.fetchone.return_value = None
        cursor.fetchall.return_value = []
        ctx = MagicMock()
        ctx.__enter__ = MagicMock(return_value=cursor)
        ctx.__exit__ = MagicMock(return_value=False)
        mock_get_cursor.return_value = ctx

        from memory.user_profile import UserProfile
        profile = UserProfile()

        llm_output = '{"updates": [{"key": "store_scale", "new_value": "small seller", "source": "user said small"}]}'
        profile._apply_updates(llm_output)
        cursor.execute.assert_called()

    @patch("memory.user_profile.get_cursor")
    def test_apply_updates_empty(self, mock_get_cursor):
        cursor = MagicMock()
        cursor.fetchall.return_value = []
        ctx = MagicMock()
        ctx.__enter__ = MagicMock(return_value=cursor)
        ctx.__exit__ = MagicMock(return_value=False)
        mock_get_cursor.return_value = ctx

        from memory.user_profile import UserProfile
        profile = UserProfile()
        profile._apply_updates('{"updates": []}')

    @patch("memory.user_profile.get_cursor")
    def test_apply_updates_invalid_json(self, mock_get_cursor):
        cursor = MagicMock()
        cursor.fetchall.return_value = []
        ctx = MagicMock()
        ctx.__enter__ = MagicMock(return_value=cursor)
        ctx.__exit__ = MagicMock(return_value=False)
        mock_get_cursor.return_value = ctx

        from memory.user_profile import UserProfile
        profile = UserProfile()
        profile._apply_updates("not json at all")
