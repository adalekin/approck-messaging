import pytest
from faststream import Context
from faststream.redis import RedisBroker, StreamSub, TestRedisBroker

from approck_messaging.models.message import MessageMedia, MessageType, TransportMessage, TransportMessageRecipient
from approck_messaging.publisher import Publisher
from approck_messaging.subscriber import Subscriber

broker = RedisBroker("redis://localhost:6379")

subscriber = Subscriber(broker=broker, my_var=666)


@subscriber.message(StreamSub("test-stream", group="test-group", consumer="1"))
async def handle(message: TransportMessage, my_var: int = Context()):
    assert my_var == 666


@pytest.mark.asyncio
async def test_basic_publish():
    test_message = TransportMessage(
        type=MessageType.VIDEO_NOTE,
        video_note=MessageMedia(id="123", name="1.mp4", url="https://example.com", type="video/mp4", status="uploaded"),
        recipient=TransportMessageRecipient(telegram_id=123),
    )

    async with TestRedisBroker(broker) as br:
        publisher = Publisher(broker=br, stream="test-stream")
        await publisher.send_message(test_message)

        handle.mock.assert_called_once_with(test_message.model_dump(mode="json"))
