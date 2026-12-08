package pt.nicolau.megalofobia.entidade;

import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

import pt.nicolau.megalofobia.Megalofobia;
import pt.nicolau.megalofobia.Veiculos;
import pt.nicolau.megalofobia.item.VeiculoItem;

/**
 * Veículo conduzível (carro ou submarino). O modelo é feito de block_displays montados como passageiros
 * (criados pelas funções do mod); esta entidade trata da física, da condução e de entrar/sair.
 */
public class VeiculoEntidade extends Entity {
	private static final EntityDataAccessor<Float> VEL_MAX = SynchedEntityData.defineId(VeiculoEntidade.class, EntityDataSerializers.FLOAT);
	private static final EntityDataAccessor<Float> PASSO = SynchedEntityData.defineId(VeiculoEntidade.class, EntityDataSerializers.FLOAT);

	private final boolean submarino;
	private float velocidade;
	private String cor = "light_blue";
	private int motor, blindagem, suspensao;

	public VeiculoEntidade(EntityType<? extends VeiculoEntidade> type, Level level) {
		super(type, level);
		this.submarino = type == Megalofobia.SUBMARINO_E;
	}

	public void configurar(String cor, int motor, int blindagem, int suspensao) {
		this.cor = cor;
		this.motor = motor;
		this.blindagem = blindagem;
		this.suspensao = suspensao;
		entityData.set(VEL_MAX, (submarino ? 0.42f : 0.55f) + 0.09f * motor);
		entityData.set(PASSO, 1.1f + 0.45f * suspensao);
	}

	@Override
	protected void defineSynchedData(SynchedEntityData.Builder builder) {
		builder.define(VEL_MAX, 0.55f);
		builder.define(PASSO, 1.1f);
	}

	@Override
	public float maxUpStep() {
		return submarino ? 0.6f : entityData.get(PASSO);
	}

	@Override
	public boolean isPickable() {
		return !isRemoved();
	}

	@Override
	public boolean canBeCollidedWith(Entity other) {
		return false;
	}

	@Override
	protected boolean canAddPassenger(Entity passenger) {
		if (passenger instanceof Display) {
			return true;
		}
		return getPassengers().stream().noneMatch(p -> p instanceof Player);
	}

	@Override
	public LivingEntity getControllingPassenger() {
		for (Entity p : getPassengers()) {
			if (p instanceof Player pl) {
				return pl;
			}
		}
		return null;
	}

	@Override
	protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scale) {
		if (passenger instanceof Player) {
			Vec3 assento = submarino ? new Vec3(0, 0.55, 0.2) : new Vec3(0, 0.5, -0.4);
			return assento.yRot(-getYRot() * ((float) Math.PI / 180f));
		}
		return Vec3.ZERO;
	}

	/** Chamado pelo UseEntityCallback (Megalofobia.init). */
	public InteractionResult aoInteragir(Player player, InteractionHand hand) {
		if (player.isSecondaryUseActive()) {
			return InteractionResult.PASS;
		}
		if (!level().isClientSide()) {
			return player.startRiding(this) ? InteractionResult.SUCCESS : InteractionResult.PASS;
		}
		return InteractionResult.SUCCESS;
	}

	@Override
	public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
		if (source.getEntity() instanceof Player p && p.isShiftKeyDown() && getControllingPassenger() == null) {
			ItemStack s = new ItemStack(submarino ? Megalofobia.SUBMARINO : Megalofobia.CARRO);
			VeiculoItem.setCor(s, Veiculos.indiceCor(cor));
			VeiculoItem.setNivel(s, 0, motor);
			VeiculoItem.setNivel(s, 1, blindagem);
			VeiculoItem.setNivel(s, 2, suspensao);
			if (!p.getInventory().add(s)) {
				spawnAtLocation(level, s);
			}
			for (Entity e : getPassengers()) {
				if (e instanceof Display) {
					e.discard();
				}
			}
			discard();
			return true;
		}
		return false;
	}

	@Override
	public void tick() {
		super.tick();
		if (!level().isClientSide()) {
			for (Entity e : getPassengers()) {
				if (e instanceof Display) {
					e.setYRot(getYRot());
				} else if (e instanceof Player p && tickCount % 20 == 0) {
					if (submarino) {
						p.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 60, 0, false, false));
						p.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 300, 0, false, false));
					}
					if (blindagem > 0) {
						p.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 60, blindagem - 1, false, false));
					}
				}
			}
		}
		if (isLocalInstanceAuthoritative()) {
			mover();
		}
	}

	private void mover() {
		float frente = 0, lado = 0;
		LivingEntity c = getControllingPassenger();
		if (c instanceof Player p) {
			frente = p.zza;
			lado = p.xxa;
		}
		float max = entityData.get(VEL_MAX);
		velocidade += frente * (submarino ? 0.025f : 0.035f);
		if (frente == 0) {
			velocidade *= 0.9f;
		}
		velocidade = Math.max(-0.2f, Math.min(max, velocidade));
		if (Math.abs(velocidade) > 0.01f || submarino) {
			setYRot(getYRot() - lado * (submarino ? 3.0f : 4.5f) * (velocidade < 0 ? -1 : 1));
		}
		double rad = Math.toRadians(getYRot());
		double fx = -Math.sin(rad), fz = Math.cos(rad);
		Vec3 dm = getDeltaMovement();
		double vy;
		if (submarino && isInWater()) {
			float pitch = c != null ? c.getXRot() : 0;
			double incl = -Math.sin(Math.toRadians(pitch));
			double hor = Math.cos(Math.toRadians(pitch));
			fx *= hor;
			fz *= hor;
			vy = velocidade * incl;
		} else if (isInWater()) {
			vy = 0.06;                           // o carro flutua
		} else {
			vy = onGround() ? -0.04 : Math.max(-1.5, dm.y - 0.08);
		}
		Vec3 nova = new Vec3(fx * velocidade, vy, fz * velocidade);
		setDeltaMovement(nova);
		move(MoverType.SELF, nova);
		if (horizontalCollision && !submarino) {
			velocidade *= 0.5f;
		}
	}

	@Override
	protected void readAdditionalSaveData(ValueInput input) {
		configurar(input.getStringOr("cor", "light_blue"), input.getIntOr("motor", 0), input.getIntOr("blindagem", 0), input.getIntOr("suspensao", 0));
	}

	@Override
	protected void addAdditionalSaveData(ValueOutput output) {
		output.putString("cor", cor);
		output.putInt("motor", motor);
		output.putInt("blindagem", blindagem);
		output.putInt("suspensao", suspensao);
	}
}
