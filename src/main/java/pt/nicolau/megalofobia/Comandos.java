package pt.nicolau.megalofobia;

import net.minecraft.commands.CommandSourceStack;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec2;
import net.minecraft.world.phys.Vec3;

/** Corre funções do datapack do mod a partir do Java (criaturas e veículos são montados pelas funções). */
public final class Comandos {
	private Comandos() {
	}

	public static void executar(ServerLevel level, Vec3 pos, float yaw, String comando) {
		MinecraftServer server = level.getServer();
		CommandSourceStack fonte = server.createCommandSourceStack()
				.withLevel(level)
				.withPosition(pos)
				.withRotation(new Vec2(0, yaw))
				.withSuppressedOutput();
		server.getCommands().performPrefixedCommand(fonte, comando);
	}
}
