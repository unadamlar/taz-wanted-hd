// Look level 4: the renderer on the real Direct3D 9 device. No Direct3D 8 types here, since d3d8.h and
// d3d9.h can't be in one file: look.c classifies the game's draws, hd.c does the rendering.
#pragma once
struct IDirect3DDevice9;
typedef struct IDirect3DDevice9 *hd_dev;
struct IDirect3DVertexBuffer9;
struct IDirect3DIndexBuffer9;
struct IDirect3DBaseTexture9;

enum { TASMANIA_INTRO = 34, ZOO_START = 35 };
static inline int moving_set(int scene) { return scene == 0 || scene == TASMANIA_INTRO || scene == ZOO_START; }

int hd_load(hd_dev d, int scene);       // 0: no data for this scene
void hd_unload(void);
int hd_loaded(void);
void hd_sprite_swap(struct IDirect3DDevice9 *d, unsigned long long hash); // the Remaster art for a card Taz's spin throws (dust, crumb, flower, leaf), until hd_sprite_restore
void hd_sprite_restore(struct IDirect3DDevice9 *d);
void hd_reset(void);                    // before a device Reset
int capture_tests(void);                // tests=1 in the ini
int hd_lost(void);                      // since the last call, a Reset dropped the scene's data
int hd_hidden(unsigned long long hash); // a game texture whose world draws are dropped
int hd_shade(unsigned long long hash);  // a baked shadow decal, dropped everywhere

void hd_clear_colour(unsigned long rgb); // exposed corners of the opening's tilted backdrop
void hd_redirect(hd_dev d);             // the game's next 3D draws land in our HDR target
void hd_rebind(hd_dev d, int on_bb);    // the game set a target: the back buffer again, or its own
int hd_redirected(void);
int hd_post_done(void);
void hd_camera_flash(const float *p, const float *radius, const float *axis);
void hd_post(hd_dev d);                 // resolve, bloom, tone map to the back buffer
int hd_scenery(hd_dev d, const float *world);
void hd_story(hd_dev d, int opening, int video);
void hd_frame_end(hd_dev d);
void hd_set_paused(int on);             // the level goes soft and dim behind the pause menu

void hd_camera(hd_dev d);               // reads the game's view and projection
const float *hd_view(void);             // 4x4
const float *hd_proj(void);

// Depth of the world and additions (AO, water), once per frame, before the world is shaded.
int hd_prepass_needed(void);
void hd_prepass_begin(hd_dev d);
void hd_prepass_end(hd_dev d);

// Static sun map, built once per scene from the same draws.
int hd_shadow_needed(void);
int hd_live_door_shadows(void);
void hd_door_shadow(unsigned leaf, int type, unsigned count, unsigned vertices, const void *data, const float *world);
void hd_shadow_begin(hd_dev d);
void hd_shadow_end(hd_dev d);

// Near-field sun map around the characters and their surroundings, per frame.
void hd_cmap_begin(hd_dev d, const float *centre, float half_width);
void hd_cmap_none(void);                // no casters this frame: stop sampling the last map
const float *hd_cmap_clip(void);        // 4x4 clip rows
void hd_cmap_draw(hd_dev d, struct IDirect3DVertexBuffer9 *v, unsigned stride, int type, unsigned start, unsigned count,
                  const float *bones, const float *light, int nbones);
void hd_cmap_prop(hd_dev d, struct IDirect3DVertexBuffer9 *v, int type, unsigned start, unsigned count, const float *world,
                  struct IDirect3DBaseTexture9 *tex);
void hd_cmap_near(hd_dev d);            // look geometry instances whose chunks reach the map
void hd_cmap_end(hd_dev d);

// Game surfaces through our shaders.
void hd_world_begin(hd_dev d, const float *world);  // saves state, sets shaders' common state
void hd_world_material(hd_dev d, unsigned long long hash, int paint);
void hd_world_end(hd_dev d);
struct IDirect3DBaseTexture9 *hd_world_quick(hd_dev d, const float *world, unsigned long long hash, int paint);
void hd_world_restore_paint(hd_dev d, struct IDirect3DBaseTexture9 *base); // quick draw's old stage 0, if returned
int hd_swapped(unsigned long long h, const float *at); // at NULL: on any replaced object
void hd_world_float(hd_dev d, float y); // after hd_world_quick: nothing below y
void hd_world_quick_end(hd_dev d);
int hd_solid_texture(unsigned long long hash);   // some draw with this texture has a solid replacement
int hd_solid_proto(unsigned long long key, unsigned long long tex); // its prototype, by the draw's vertices and texture; -1 none
int hd_solid_claim(int proto, const float *world, int casts); // 0: already drawn at this transform this frame
void hd_solid_draw(hd_dev d, int proto, const float *world);
void hd_solid_flush(hd_dev d);   // draws the queued solid replacements
void hd_merge_buffers(hd_dev d, struct IDirect3DVertexBuffer9 *v, struct IDirect3DIndexBuffer9 *i);
void hd_merge_draw(hd_dev d, unsigned nverts, unsigned first, unsigned tris);
void hd_invalidate(void);                 // the game changed the camera or wrote our constants
void hd_set_origin(float x, float y, float z); // shifts the additions of the next hd_load
int hd_space_begin(hd_dev d, unsigned long long hash); // 1: draw the game's panel now, then call hd_space_end
void hd_space_end(hd_dev d);
void hd_sky(hd_dev d);                  // once per frame, before the game's first 3D draw
void hd_additions(hd_dev d);            // additions and water, once per frame after the first world flush
int hd_additions_done(void);

// One additive game sprite, blended so it can't burn out.
void hd_glow_begin(hd_dev d, float scale, float strength, float ribbon); // ribbon > 0: the tutorial book's ribbon, added like the game does, at that strength
void hd_glow_end(hd_dev d, unsigned long dest_blend);
void hd_zeppelin_field(hd_dev d, int on);  // the zeppelin's untextured, vertex-coloured force field

// Characters: pixel shader and constants around one draw.
struct IDirect3DTexture9;
void hd_char_begin(hd_dev d, const float *model_rows, float use_tex, float use_colour, float scale, const float *style, struct IDirect3DTexture9 *fur);
void hd_prop_begin(hd_dev d, const float *world, const float *style, struct IDirect3DTexture9 *fur); // then draw, hd_char_end
void hd_char_end(hd_dev d);
void hd_char_alpha(hd_dev d, int on);
