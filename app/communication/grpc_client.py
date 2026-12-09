import logging
import grpc

from app.communication.protocol import inference_pb2
from app.communication.protocol import inference_pb2_grpc

logger = logging.getLogger("distributed-memory-grid.grpc-client")


class GRPCClient:
    """Client for communicating with a gRPC inference server."""

    def __init__(self, host="127.0.0.1", port=50051):
        self.host = host
        self.port = port
        self.address = f"{host}:{port}"

        self.channel = None
        self.stub = None

    async def connect(self):
        """Connect to the gRPC server."""

        if self.channel is not None:
            return

        self.channel = grpc.aio.insecure_channel(
            self.address
        )

        self.stub = inference_pb2_grpc.InferenceServiceStub(
            self.channel
        )

        try:
            await self.channel.channel_ready()
            logger.info("Connected to gRPC server: %s", self.address)

        except Exception:
            await self.close()
            logger.exception("Could not connect to gRPC server.")
            raise

    async def register_worker(
        self,
        worker_id: str,
        host: str,
        port: int
    ):
        """Register a worker with the master node."""

        self._check_connection()

        request = inference_pb2.WorkerRegistrationRequest(
            worker_id=worker_id,
            host=host,
            port=port
        )

        return await self.stub.RegisterWorker(request)

    async def send_heartbeat(self, worker_id: str):
        """Send a heartbeat to the master node."""

        self._check_connection()

        request = inference_pb2.HeartbeatRequest(
            worker_id=worker_id
        )

        return await self.stub.SendHeartbeat(request)

    async def generate_inference(
        self,
        prompt: str,
        request_id: str = "",
        max_new_tokens: int = 100,
        temperature: float = 0.7
    ):
        """Send an inference request to the server."""

        self._check_connection()

        request = inference_pb2.InferenceRequest(
            request_id=request_id,
            prompt=prompt,
            max_new_tokens=max_new_tokens,
            temperature=temperature
        )

        return await self.stub.GenerateInference(request)

    async def get_worker_status(self, worker_id: str):
        """Retrieve worker status."""

        self._check_connection()

        request = inference_pb2.WorkerStatusRequest(
            worker_id=worker_id
        )

        return await self.stub.GetWorkerStatus(request)

    def _check_connection(self):
        """Ensure the client is connected."""

        if self.channel is None or self.stub is None:
            raise RuntimeError(
                "Client is not connected. Call connect() first."
            )

    async def close(self):
        """Close the gRPC connection."""

        if self.channel is not None:
            await self.channel.close()

            self.channel = None
            self.stub = None

            logger.info("gRPC client connection closed.")


async def main():
    """Run a basic client connection test."""

    logging.basicConfig(level=logging.INFO)

    client = GRPCClient(
        host="127.0.0.1",
        port=50051
    )

    try:
        await client.connect()

        print("Connected to gRPC server successfully.")

        response = await client.get_worker_status(
            worker_id="worker-1"
        )

        print("\nWORKER STATUS")
        print("-------------")
        print(response)

    except grpc.aio.AioRpcError as error:
        print("gRPC communication failed:", error.details())

    finally:
        await client.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())