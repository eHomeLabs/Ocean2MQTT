"""Contrôle du retour radio des sorties D2-01."""
import asyncio
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

from ocean2mqtt.core import device
from ocean2mqtt.core.esp3 import RORG_VLD, RadioTelegram
from ocean2mqtt.core.gateway import GatewayError


class OutputConfirmation(IsolatedAsyncioTestCase):
    def setUp(self):
        self.enterContext(patch.object(device, "OUTPUT_REPORT_DELAY", 0.01))
        self.enterContext(patch.object(device, "OUTPUT_QUERY_TIMEOUT", 0.01))
        product = SimpleNamespace(channels=2, eep="D2-01-12", decoder=None)
        self.relay = device.Device(self, product, 123, 0, "test", "Relais")
        self.relay.state["output_0"] = True
        self.sent = []
        self.reply = lambda: None

    def sender_id(self, offset):
        return 42

    async def send_radio(self, rorg, payload, sender, destination):
        self.sent.append(payload.hex())
        self.reply()

    def report(self, data):
        self.relay._on_telegram(RadioTelegram(RORG_VLD, bytes.fromhex(data), 123))

    async def test_no_reply(self):
        with self.assertRaises(GatewayError):
            await self.relay.set_output(0, False)
        self.assertTrue(self.relay.state["output_0"])
        self.assertEqual(self.sent, ["010000", "0300"] * 3)

    async def test_wrong_channel_and_stale_cache(self):
        self.reply = lambda: self.report("040164")
        with self.assertRaises(GatewayError):
            await self.relay.set_output(0, True)
        self.assertEqual(len(self.sent), 6)

    async def test_lost_command_then_success(self):
        def reply():
            if len(self.sent) == 2:
                self.report("040064")
            if len(self.sent) == 3:
                self.report("040000")

        self.reply = reply
        await self.relay.set_output(0, False)
        self.assertFalse(self.relay.state["output_0"])
        self.assertEqual(self.sent, ["010000", "0300", "010000"])

    async def test_query_confirms_single_channel(self):
        self.relay.product.channels = 1
        self.reply = lambda: self.report("040000") if len(self.sent) == 2 else None
        await self.relay.set_output(0, False)
        self.assertEqual(self.sent, ["010000", "031e"])

    async def test_superseded(self):
        first = asyncio.create_task(self.relay.set_output(0, False))
        await asyncio.sleep(0)
        self.reply = lambda: self.report("040064")
        await self.relay.set_output(0, True)
        with self.assertRaises(GatewayError):
            await first
        self.assertEqual(self.sent, ["010000", "010064"])

    async def test_timer(self):
        self.relay.settings["delay_off_0"] = 10
        with self.assertRaises(GatewayError):
            await self.relay.set_output(0, False)
        self.assertEqual(self.sent, ["010000", "0300"])
