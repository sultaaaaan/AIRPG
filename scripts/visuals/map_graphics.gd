class_name MapGraphics
extends RefCounted
## Ambient occlusion, soft sun shadows, MSAA and TAA of one map: the test arena and Valroche.
## They belong to the viewport and the renderer, so a map takes them back with restore() when it leaves.

var ssao := true
var soft_shadows := true
var msaa: Viewport.MSAA = Viewport.MSAA_4X
## Accumulates multiple frames to smooth shading and shadow-filter noise.
var taa := true
## Higher resolution and more PCSS filter samples for character self-shadows.
var fine_shadows := true
## Samples of the soft edge. The high one costs a third of the frame when shadows fill the screen,
## with TAA the medium one looks the same in a town.
var shadow_filter := RenderingServer.SHADOW_QUALITY_SOFT_HIGH
## Angular size of the sun and moon in degrees, gives shadows that soften with distance (PCSS).
var sun_size := 1.8
## The same for a town: shadows fall from tall houses and would melt away.
const TOWN_SUN := 0.7

## The map has its own light and occlusion: they are only switched off or on, not reshaped.
var own_look := false

var _viewport: Viewport
var _environment: Environment
var _sun: DirectionalLight3D
## What the map and the project had before.
var _before := {}


## Arguments after -- for comparisons: no-ssao, no-soft, no-taa, no-fine, msaa=0, msaa=2, msaa=4, filter=high, filter=medium.
func read_arguments() -> void:
	var args := OS.get_cmdline_user_args()
	ssao = ssao and not "no-ssao" in args
	soft_shadows = soft_shadows and not "no-soft" in args
	taa = taa and not "no-taa" in args
	fine_shadows = fine_shadows and not "no-fine" in args
	if "filter=high" in args: shadow_filter = RenderingServer.SHADOW_QUALITY_SOFT_HIGH
	if "filter=medium" in args: shadow_filter = RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	if "msaa=0" in args: msaa = Viewport.MSAA_DISABLED
	if "msaa=2" in args: msaa = Viewport.MSAA_2X
	if "msaa=4" in args: msaa = Viewport.MSAA_4X


## Changes the environment in place: give it a copy when other maps share it.
## The fields above are the best this map gets, the settings of the player take away from it.
func apply(viewport: Viewport, environment: Environment, sun: DirectionalLight3D) -> void:
	if _viewport == null:
		_before = {
			"msaa": viewport.msaa_3d, "taa": viewport.use_taa, "fxaa": viewport.screen_space_aa,
			"scale": viewport.scaling_3d_scale, "mode": viewport.scaling_3d_mode, "lod": viewport.mesh_lod_threshold,
		}
		GraphicsSettings.changed.connect(refresh)
	_viewport = viewport
	_environment = environment
	_sun = sun
	_before.merge({
		"glow": environment.glow_enabled, "ssao": environment.ssao_enabled, "ssil": environment.ssil_enabled,
		"angle": sun.light_angular_distance, "blur": sun.shadow_blur,
	}, true)
	refresh()


## Also runs when the player changes a setting.
func refresh() -> void:
	if not is_instance_valid(_viewport) or not is_instance_valid(_sun):
		return
	var chosen: Dictionary = GraphicsSettings.values
	_viewport.msaa_3d = mini(msaa, [0, 0, 1, 1, 2][chosen["msaa"]]) as Viewport.MSAA
	_viewport.use_taa = taa and chosen["taa"]
	_viewport.screen_space_aa = Viewport.SCREEN_SPACE_AA_FXAA if chosen["fxaa"] else Viewport.SCREEN_SPACE_AA_DISABLED
	_viewport.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if chosen["scale"] < 1.0 else Viewport.SCALING_3D_MODE_BILINEAR
	_viewport.scaling_3d_scale = chosen["scale"]
	_viewport.mesh_lod_threshold = [4.0, 2.0, 1.0][chosen["distance"]]
	_environment.glow_enabled = _before["glow"] and chosen["glow"]
	_refresh_occlusion(chosen["ssao"])
	_refresh_shadows(chosen["shadows"], soft_shadows and chosen["soft"])


func _refresh_occlusion(level: int) -> void:
	# SSAO quality is renderer-wide, full resolution on the highest level.
	RenderingServer.environment_set_ssao_quality(
		RenderingServer.ENV_SSAO_QUALITY_HIGH if level == 2 else RenderingServer.ENV_SSAO_QUALITY_LOW,
		level < 2, 0.5, 3 if level == 2 else 2,
		float(ProjectSettings.get_setting("rendering/environment/ssao/fadeout_from")),
		float(ProjectSettings.get_setting("rendering/environment/ssao/fadeout_to"))
	)
	_environment.ssil_enabled = _before["ssil"] and level == 2
	if own_look:
		_environment.ssao_enabled = _before["ssao"] and level > 0
		return
	# Keep SSAO focused on contact shadows rather than broad dark halos.
	_environment.ssao_enabled = ssao and level > 0
	_environment.ssao_radius = 1.35
	_environment.ssao_intensity = 2.5
	_environment.ssao_power = 1.45
	_environment.ssao_detail = 0.65
	_environment.ssao_sharpness = 0.90
	_environment.ssao_light_affect = 0.25


func _refresh_shadows(level: int, soft: bool) -> void:
	_sun.shadow_enabled = level > 0
	if not fine_shadows:
		_restore_shadow_quality()
	elif level > 0:
		RenderingServer.directional_shadow_atlas_set_size([0, 2048, 4096, 8192][level], true)
		RenderingServer.directional_soft_shadow_filter_set_quality(
			mini(shadow_filter, [0, RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW,
				RenderingServer.SHADOW_QUALITY_SOFT_LOW, shadow_filter][level]) as RenderingServer.ShadowQuality
		)
	# Angular size activates contact-hardening (PCSS) shadows in Forward+.
	# The same directional light serves the sun and moon.
	if own_look:
		_sun.light_angular_distance = _before["angle"] if soft else 0.0
		_sun.shadow_blur = _before["blur"] if soft else 1.0
	else:
		_sun.light_angular_distance = sun_size if soft else 0.0
		_sun.shadow_blur = 1.2 if soft else 1.0


## Project defaults before entering another map or the main menu.
func restore() -> void:
	if GraphicsSettings.changed.is_connected(refresh):
		GraphicsSettings.changed.disconnect(refresh)
	if not is_instance_valid(_viewport):
		return
	_viewport.msaa_3d = _before["msaa"]
	_viewport.use_taa = _before["taa"]
	_viewport.screen_space_aa = _before["fxaa"]
	_viewport.scaling_3d_scale = _before["scale"]
	_viewport.scaling_3d_mode = _before["mode"]
	_viewport.mesh_lod_threshold = _before["lod"]
	_viewport = null
	_restore_shadow_quality()
	const SSAO := "rendering/environment/ssao/"
	RenderingServer.environment_set_ssao_quality(
		int(ProjectSettings.get_setting(SSAO + "quality")) as RenderingServer.EnvironmentSSAOQuality,
		bool(ProjectSettings.get_setting(SSAO + "half_size")),
		float(ProjectSettings.get_setting(SSAO + "adaptive_target")),
		int(ProjectSettings.get_setting(SSAO + "blur_passes")),
		float(ProjectSettings.get_setting(SSAO + "fadeout_from")),
		float(ProjectSettings.get_setting(SSAO + "fadeout_to"))
	)


func _restore_shadow_quality() -> void:
	const SHADOW := "rendering/lights_and_shadows/directional_shadow/"
	RenderingServer.directional_shadow_atlas_set_size(
		int(ProjectSettings.get_setting(SHADOW + "size")),
		bool(ProjectSettings.get_setting(SHADOW + "16_bits"))
	)
	RenderingServer.directional_soft_shadow_filter_set_quality(
		int(ProjectSettings.get_setting(SHADOW + "soft_shadow_filter_quality")) as RenderingServer.ShadowQuality
	)
