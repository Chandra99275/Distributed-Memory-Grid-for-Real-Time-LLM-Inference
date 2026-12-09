import asyncio
import logging
import grpc

from app.communication.protocol import inference_pb2
from app.communication.protocol import inference_pb2_grpc

logger = logging.getLogger("distributed-memory-grid.grpc-server")


class InferenceService(
    inference_pb2_grpc.InferenceServiceServicer
):
    """Implements the gRPC inference communication service."""

    def __init__(
        self,
        master_node=None,
        worker_node=None,
        inference_engine=None
    ):
        self.master_node = master_node
        self.worker_node = worker_node
        self.inference_engine = inference_engine

    async def RegisterWorker(self, request, context):
        """Register a worker with the master node."""

        if self.master_node is None:
            return inference_pb2.WorkerRegistrationResponse(
                success=False,
                message="Master Node is not configured.",
                worker_id=request.worker_id
            )

        try:
            await self.master_node.register_worker(
                worker_id=request.worker_id,
                host=request.host,
                port=request.port
            )

            return inference_pb2.WorkerRegistrationResponse(
                success=True,
                message="Worker registered successfully.",
                worker_id=request.worker_id
            )

        except Exception as error:
            logger.exception("Worker registration failed.")

            return inference_pb2.WorkerRegistrationResponse(
                success=False,
                message=str(error),
                worker_id=request.worker_id
            )

    async def SendHeartbeat(self, request, context):
        """Receive a worker heartbeat."""

        if self.master_node is None:
            return inference_pb2.HeartbeatResponse(
                success=False,
                message="Master Node is not configured."
            )

        success = await self.master_node.worker_heartbeat(
            request.worker_id
        )

        return inference_pb2.HeartbeatResponse(
            success=success,
            message=(
                "Heartbeat received."
                if success
                else "Worker is not registered."
            )
        )

    async def GenerateInference(self, request, context):
        """Execute an inference request."""

        if self.inference_engine is None:
            return inference_pb2.InferenceResponse(
                success=False,
                request_id=request.request_id,
                error="Inference Engine is not configured."
            )

        try:
            if not self.inference_engine.is_initialized:
                return inference_pb2.InferenceResponse(
                    success=False,
                    request_id=request.request_id,
                    error="Inference Engine is not initialized."
                )

            result = await self.inference_engine.generate(
                prompt=request.prompt,
                max_new_tokens=(
                    request.max_new_tokens
                    if request.max_new_tokens > 0
                    else None
                ),
                temperature=(
                    request.temperature
                    if request.temperature > 0
                    else None
                )
            )

            return inference_pb2.InferenceResponse(
                success=True,
                request_id=request.request_id or result["request_id"],
                response=result["response"],
                execution_time_seconds=result[
                    "execution_time_seconds"
                ]
            )

        except Exception as error:
            logger.exception("Inference request failed.")

            return inference_pb2.InferenceResponse(
                success=False,
                request_id=request.request_id,
                error=str(error)
            )

    async def GetWorkerStatus(self, request, context):
        """Return the status of a worker."""

        if self.worker_node is not None:
            status = self.worker_node.get_status()

            if (
                request.worker_id
                and request.worker_id != status["worker_id"]
            ):
                return inference_pb2.WorkerStatusResponse(
                    success=False,
                    worker_id=request.worker_id,
                    status="not_found"
                )

            return inference_pb2.WorkerStatusResponse(
                success=True,
                worker_id=status["worker_id"],
                status=status["status"],
                total_requests=status["total_requests"]
            )

        if self.master_node is not None:
            worker = await self.master_node.get_worker(
                request.worker_id
            )

            if worker is None:
                return inference_pb2.WorkerStatusResponse(
                    success=False,
                    worker_id=request.worker_id,
                    status="not_found"
                )

            return inference_pb2.WorkerStatusResponse(
                success=True,
                worker_id=worker["worker_id"],
                status=worker["status"],
                total_requests=worker["total_requests"]
            )

        return inference_pb2.WorkerStatusResponse(
            success=False,
            worker_id=request.worker_id,
            status="unavailable"
        )


class GRPCServer:
    """Manages the asynchronous gRPC server."""

    def __init__(
        self,
        host="127.0.0.1",
        port=50051,
        master_node=None,
        worker_node=None,
        inference_engine=None
    ):
        self.host = host
        self.port = port
        self.address = f"{host}:{port}"

        self.master_node = master_node
        self.worker_node = worker_node
        self.inference_engine = inference_engine

        self.server = None
        self.is_running = False

    async def start(self):
        """Create and start the gRPC server."""

        if self.is_running:
            logger.warning("gRPC server is already running.")
            return

        self.server = grpc.aio.server()

        service = InferenceService(
            master_node=self.master_node,
            worker_node=self.worker_node,
            inference_engine=self.inference_engine
        )

        inference_pb2_grpc.add_InferenceServiceServicer_to_server(
            service,
            self.server
        )

        self.server.add_insecure_port(self.address)

        await self.server.start()

        self.is_running = True

        logger.info("gRPC server started at %s", self.address)

    async def wait_for_termination(self):
        """Wait until the gRPC server is stopped."""

        if self.server is None:
            raise RuntimeError("gRPC server has not been started.")

        await self.server.wait_for_termination()

    async def stop(self, grace=5):
        """Gracefully stop the gRPC server."""

        if self.server is None:
            return

        await self.server.stop(grace)

        self.is_running = False

        logger.info("gRPC server stopped.")


async def main():
    """Start a basic gRPC server for testing."""

    logging.basicConfig(level=logging.INFO)

    server = GRPCServer(
        host="127.0.0.1",
        port=50051
    )

    try:
        await server.start()
        print(f"gRPC server running at {server.address}")
        await server.wait_for_termination()

    finally:
        await server.stop()


if __name__ == "__main__":
    asyncio.run(main())