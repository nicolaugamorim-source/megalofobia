package pt.nicolau.megalofobia;

import java.util.ArrayList;
import java.util.List;

import com.mojang.serialization.Codec;

import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Player;

import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentSyncPredicate;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;

/** Itens já pesquisados por cada jogador (guardado no jogador, sincronizado com o cliente). */
public final class Pesquisas {
	private Pesquisas() {
	}

	public static final AttachmentType<List<String>> TIPO = AttachmentRegistry.create(
			Identifier.fromNamespaceAndPath(Megalofobia.NS, "pesquisas"),
			builder -> builder
					.initializer(List::of)
					.persistent(Codec.STRING.listOf())
					.syncWith(ByteBufCodecs.STRING_UTF8.apply(ByteBufCodecs.list()), AttachmentSyncPredicate.targetOnly())
					.copyOnDeath());

	public static void init() {
		// carrega a classe (regista o tipo)
	}

	public static List<String> de(Player player) {
		List<String> l = player.getAttached(TIPO);
		return l == null ? List.of() : l;
	}

	public static boolean sabe(Player player, String item) {
		return de(player).contains(item);
	}

	public static void adicionar(Player player, String item) {
		if (sabe(player, item)) {
			return;
		}
		List<String> nova = new ArrayList<>(de(player));
		nova.add(item);
		player.setAttached(TIPO, List.copyOf(nova));
	}
}
