package pt.nicolau.megalofobia.cliente;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.client.renderer.entity.NoopRenderer;

import pt.nicolau.megalofobia.Megalofobia;

public class MegalofobiaCliente implements ClientModInitializer {
	@Override
	public void onInitializeClient() {
		MenuScreens.register(Megalofobia.PESQUISA_MENU, PesquisaScreen::new);
		MenuScreens.register(Megalofobia.FABRICADOR_MENU, FabricadorScreen::new);
		MenuScreens.register(Megalofobia.VEICULOS_MENU, VeiculosScreen::new);
		// o modelo dos veículos são block_displays (passageiros); a entidade em si não desenha nada
		EntityRendererRegistry.register(Megalofobia.CARRO_E, NoopRenderer::new);
		EntityRendererRegistry.register(Megalofobia.SUBMARINO_E, NoopRenderer::new);
	}
}
