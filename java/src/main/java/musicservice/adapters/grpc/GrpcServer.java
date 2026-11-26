package musicservice.adapters.grpc;

import io.grpc.Server;
import io.grpc.netty.shaded.io.grpc.netty.NettyServerBuilder;
import io.grpc.netty.shaded.io.netty.channel.nio.NioEventLoopGroup;
import io.grpc.netty.shaded.io.netty.channel.socket.nio.NioServerSocketChannel;
import io.grpc.protobuf.services.HealthStatusManager;
import musicservice.config.DatabaseHealth;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.SmartLifecycle;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

@Component
@Profile("grpc")
class GrpcServer implements SmartLifecycle {
    private final GrpcApi api;
    private final DatabaseHealth database;
    private final int port;
    private final int threads;
    private final HealthStatusManager health = new HealthStatusManager();
    private ExecutorService executor;
    private NioEventLoopGroup boss;
    private NioEventLoopGroup io;
    private Server server;

    GrpcServer(GrpcApi api, DatabaseHealth database, @Value("${music.grpc.port}") int port,
               @Value("${SERVER_THREADS:16}") int threads) {
        this.api = api;
        this.database = database;
        this.port = port;
        this.threads = threads;
    }

    @Override
    public void start() {
        database.check();
        boss = new NioEventLoopGroup(1);
        io = new NioEventLoopGroup(2);
        executor = Executors.newFixedThreadPool(threads);
        try {
            server = NettyServerBuilder.forPort(port)
                    .channelType(NioServerSocketChannel.class).bossEventLoopGroup(boss).workerEventLoopGroup(io)
                    .executor(executor).addService(api).addService(health.getHealthService()).build().start();
        } catch (IOException | RuntimeException error) {
            stopExecutors();
            throw new IllegalStateException("Falha ao iniciar gRPC", error);
        }
    }

    @Override
    public void stop() {
        health.enterTerminalState();
        server.shutdown();
        try {
            if (!server.awaitTermination(3, TimeUnit.SECONDS)) {
                server.shutdownNow();
            }
        } catch (InterruptedException error) {
            server.shutdownNow();
            Thread.currentThread().interrupt();
        } finally {
            stopExecutors();
        }
    }

    private void stopExecutors() {
        executor.shutdown();
        boss.shutdownGracefully();
        io.shutdownGracefully();
    }

    @Override
    public boolean isRunning() {
        return server != null && !server.isShutdown();
    }
}
