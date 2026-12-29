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

var _viewport: Viewport
var _previous_msaa: Viewport.MSAA
var _previous_taa: bool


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
func apply(viewport: Viewport, environment: Environment, sun: DirectionalLight3D) -> void:
	if _viewport == null:
		_viewport = viewport
		_previous_msaa = viewport.msaa_3d
		_previous_taa = viewport.use_taa
	viewport.msaa_3d = msaa
	viewport.use_taa = taa
	if fine_shadows:
		RenderingServer.directional_shadow_atlas_set_size(8192, true)
		RenderingServer.directional_soft_shadow_filter_set_quality(shadow_filter)
	else:
		_restore_shadow_quality()
	# SSAO quality is renderer-wide, full resolution here.
	RenderingServer.environment_set_ssao_quality(
		RenderingServer.ENV_SSAO_QUALITY_HIGH, false, 0.5, 3,
		float(ProjectSettings.get_setting("rendering/environment/ssao/fadeout_from")),
		float(ProjectSettings.get_setting("rendering/environment/ssao/fadeout_to"))
	)
	# Keep SSAO focused on contact shadows rather than broad dark halos.
	environment.ssao_enabled = ssao
	environment.ssao_radius = 1.35
	environment.ssao_intensity = 2.5
	environment.ssao_power = 1.45
	environment.ssao_detail = 0.65
	environment.ssao_sharpness = 0.90
	environment.ssao_light_affect = 0.25
	# Angular size activates contact-hardening (PCSS) shadows in Forward+.
	# The same directional light serves the sun and moon.
	sun.shadow_enabled = true
	sun.light_angular_distance = sun_size if soft_shadows else 0.0
	sun.shadow_blur = 1.2 if soft_shadows else 1.0


## Project defaults before entering another map or the main menu.
func restore() -> void:
	if not is_instance_valid(_viewport):
		return
	_viewport.msaa_3d = _previous_msaa
	_viewport.use_taa = _previous_taa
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
