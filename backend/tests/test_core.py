import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app import chat, config, demo, knowledge, prompts, verify  # noqa: E402
from app.providers import get_provider  # noqa: E402
from app.providers.base import Provider, ProviderError  # noqa: E402
from app.server import Handler  # noqa: E402


def msgs(*texts):
    out = []
    for i, t in enumerate(texts):
        out.append({"role": "user" if i % 2 == 0 else "assistant", "content": t})
    return out


class VerifyTests(unittest.TestCase):
    def test_plain_reply_untouched(self):
        r, f = verify.verify_reply("It may be a water problem. Please ask the KVK.", [], "en")
        self.assertEqual(f, [])
        self.assertIn("water problem", r)

    def test_dosage_removed_when_unverified(self):
        r, f = verify.verify_reply("Possibly nitrogen shortage. Apply 25 kg per acre. Ask your KVK.", [{"verified": False}], "en")
        self.assertNotIn("25 kg", r)
        self.assertIn("Possibly nitrogen shortage.", r)
        self.assertIn("dosage_removed_unverified", f)

    def test_dosage_kept_with_verified_source(self):
        r, f = verify.verify_reply("Apply 25 kg per acre.", [{"verified": True}], "en")
        self.assertIn("25 kg", r)

    def test_telugu_dose_detected_and_referral_in_telugu(self):
        r, f = verify.verify_reply("ఎకరాకు 2 కిలోలు వేయండి. నీరు చూడండి.", [], "te")
        self.assertNotIn("కిలో", r.split("దయచేసి")[0])
        self.assertIn("KVK", r)

    def test_days_and_plain_numbers_not_flagged(self):
        self.assertFalse(verify.has_dose("It is 30 days after transplanting."))
        self.assertFalse(verify.has_dose("నాటి 30 రోజులైంది"))


class KnowledgeAndPromptTests(unittest.TestCase):
    def test_retrieval_english_and_telugu(self):
        self.assertEqual(knowledge.retrieve(msgs("my leaves are turning yellow"))[0]["id"], "rice-yellowing-general")
        self.assertEqual(knowledge.retrieve(msgs("ఆకులపై మచ్చలు ఉన్నాయి"))[0]["id"], "rice-leaf-spots-general")
        self.assertEqual(knowledge.retrieve(msgs("hello there")), [])

    def test_seed_entries_never_marked_verified(self):
        self.assertTrue(all(not e["verified"] for e in knowledge.load_entries()))

    def test_system_prompt_contents(self):
        p = prompts.build_system_prompt("te", knowledge.retrieve(msgs("yellow leaves")))
        for needle in ("friendly, knowledgeable, cautious", "Andhra Pradesh", "[Telugu]", "[English]",
                       "INTERNAL WORKFLOW", "REFERENCE NOTES", "Telugu script", "unverified placeholder"):
            self.assertIn(needle, p)
        self.assertIn("Never state pesticide names", p)

    def test_no_notes_message(self):
        self.assertIn("No reference notes matched", prompts.build_system_prompt("en", []))


class DemoTests(unittest.TestCase):
    def test_yellow_flow_english_three_steps(self):
        r0 = demo.respond(msgs("my rice leaves are yellow"), "en")
        self.assertEqual((r0["scenario"], r0["step"], r0["demo"]), ("yellow_leaves", 0, True))
        self.assertIn("how many days", r0["reply"])
        r1 = demo.respond(msgs("my rice leaves are yellow", "q", "30 days, lower leaves, whole field"), "en")
        self.assertEqual(r1["step"], 1)
        r9 = demo.respond(msgs("yellow", "a", "x", "b", "y", "c", "z"), "en")
        self.assertEqual(r9["step"], 2)

    def test_telugu_flow(self):
        r = demo.respond(msgs("నా వరి ఆకులు పసుపు రంగులోకి మారుతున్నాయి"), "te")
        self.assertEqual(r["scenario"], "yellow_leaves")
        self.assertTrue(any("\u0C00" <= c <= "\u0C7F" for c in r["reply"]))

    def test_unmatched_gets_default(self):
        self.assertEqual(demo.respond(msgs("hi"), "en")["scenario"], "default")


class ChatTests(unittest.TestCase):
    def payload(self, mode="live", lang="en", text="my rice leaves are yellow"):
        return {"messages": [{"role": "user", "content": text}], "language": lang, "mode": mode}

    def test_live_without_key_returns_exact_message(self):
        with mock.patch.dict(os.environ, {"AI_API_KEY": ""}):
            status, body = chat.process_chat(self.payload())
        self.assertEqual(status, 503)
        self.assertEqual(body["error"]["message"], config.NOT_CONFIGURED)

    def test_placeholder_key_counts_as_unconfigured(self):
        with mock.patch.dict(os.environ, {"AI_API_KEY": "your_api_key_here"}):
            self.assertFalse(config.is_configured())

    def test_live_with_fake_provider_and_verification(self):
        class Fake(Provider):
            name = "fake"
            def chat(self, system, messages, settings):
                self.system = system
                return "Could be nutrient shortage. Use 5 g per litre. Ask the KVK."
        fake = Fake()
        with mock.patch.dict(os.environ, {"AI_API_KEY": "sk-test", "AI_PROVIDER": "openai_compatible"}), \
                mock.patch.object(chat, "get_provider", return_value=fake):
            status, body = chat.process_chat(self.payload())
        self.assertEqual(status, 200)
        self.assertFalse(body["demo"])
        self.assertNotIn("5 g", body["reply"])
        self.assertIn("dosage_removed_unverified", body["flags"])
        self.assertIn("yellow", fake.system.lower())
        self.assertTrue(body["sources"] and not body["sources"][0]["verified"])

    def test_validation(self):
        bad = [None, {}, {"messages": []}, {"messages": [{"role": "system", "content": "x"}]},
               self.payload(lang="hi"), self.payload(mode="x"),
               {"messages": [{"role": "assistant", "content": "x"}], "language": "en", "mode": "demo"},
               self.payload(text="  "), self.payload(text="a" * 3000)]
        for p in bad:
            with self.assertRaises(chat.ValidationError, msg=str(p)[:40]):
                chat.process_chat(p)

    def test_unknown_provider(self):
        with self.assertRaises(ProviderError):
            get_provider("nope")

    def test_default_mode(self):
        with mock.patch.dict(os.environ, {"AI_API_KEY": "", "DEFAULT_MODE": "auto"}):
            self.assertEqual(config.default_mode(), "demo")
        with mock.patch.dict(os.environ, {"AI_API_KEY": "sk-x", "DEFAULT_MODE": "auto"}):
            self.assertEqual(config.default_mode(), "live")


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def call(self, path, data=None, raw=None):
        body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
        req = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), data=body,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_health_and_config_do_not_leak_key(self):
        with mock.patch.dict(os.environ, {"AI_API_KEY": "sk-secret-123"}):
            self.assertEqual(self.call("/api/health"), (200, {"status": "ok"}))
            s, cfg = self.call("/api/config")
        self.assertTrue(cfg["configured"])
        self.assertNotIn("sk-secret-123", json.dumps(cfg))
        self.assertIn("te", cfg["suggestions"])

    def test_chat_demo_and_live_without_key(self):
        m = [{"role": "user", "content": "leaves yellow"}]
        s, b = self.call("/api/chat", {"messages": m, "language": "en", "mode": "demo"})
        self.assertEqual((s, b["demo"]), (200, True))
        with mock.patch.dict(os.environ, {"AI_API_KEY": ""}):
            s, b = self.call("/api/chat", {"messages": m, "language": "en", "mode": "live"})
        self.assertEqual((s, b["error"]["code"]), (503, "ai_not_configured"))

    def test_bad_requests_do_not_crash(self):
        self.assertEqual(self.call("/api/chat", raw=b"not json")[0], 400)
        self.assertEqual(self.call("/api/chat", {"messages": "x"})[0], 400)
        self.assertEqual(self.call("/api/nope")[0], 404)
        self.assertEqual(self.call("/api/health")[0], 200)  # still alive

    def test_provider_failure_returns_502(self):
        m = [{"role": "user", "content": "hi"}]
        with mock.patch.dict(os.environ, {"AI_API_KEY": "sk-x"}), \
                mock.patch.object(chat, "get_provider", side_effect=ProviderError("Could not reach the AI service.")):
            s, b = self.call("/api/chat", {"messages": m, "language": "en", "mode": "live"})
        self.assertEqual((s, b["error"]["code"]), (502, "provider_error"))


if __name__ == "__main__":
    unittest.main()
