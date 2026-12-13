// Our settings as rows in the game's own option menus: on the frontend Game Options page in place of the
// game's Widescreen row (it does nothing now), and in the pause menu's options above Exit Game. Each row
// reads "Label: value"; Select changes it, and the line under the rows describes it. Rows are the game's
// text items; their text comes from its string table, so for a moment we point one entry at ours.
#include <stdio.h>
#include <string.h>
#include "proxy.h"

typedef void *(__attribute__((thiscall)) *add_text_fn)(void *page, int string_id, int new_row);
typedef void *(__attribute__((thiscall)) *add_item_fn)(void *page, void *item, int new_row);
#define ADD_TEXT ((add_text_fn)0x544640) // new text item from a string number, added to page
#define ADD_ITEM ((add_item_fn)0x5445d0)
#define SET_TEXT ((void *(*)(void *, unsigned, ...))0x540350) // item text from a string number (printf-style)
#define STRINGS (*(BYTE **)0x6c8c08)                    // +0x20 entries of 16 bytes, first the wide text
#define LENT_STRING 0x58e                                 // "Widescreen": lends its entry while we set a text
#define WIDESCREEN_ROW ((BYTE *)0x525156)                 // Game Options: call ADD_TEXT(page, 0x58e, 1)
#define EXIT_ROW ((BYTE *)0x4c5bb7)                       // pause options: call ADD_ITEM(page, exit_game, 1)
#define FRONT_BLANK ((BYTE *)0x5254f2)                    // Game Options: ADD_ITEM(info "NULL" page, its text, 1)
#define PAUSE_VIBRATION ((BYTE *)0x4c5cdc)                // pause: ADD_TEXT(info "VIBRATION" page, 0x90, 1), unused on PC
#define FRONT_POPUP (*(void **)0x739b74)                  // a yes/no or slider popup is open
#define PAUSE_POPUP (*(void **)0x702310)
#define FRONT_INFO (*(BYTE **)(*(BYTE **)0x739b50 + 0x30)) // the line under the rows: a book of named pages
#define PAUSE_INFO (*(BYTE **)(*(BYTE **)0x70230c + 0x20))
typedef void *(__attribute__((thiscall)) *add_page_fn)(void *book, const char *name, int, int, int);
typedef void (__attribute__((thiscall)) *show_page_fn)(void *book, const char *name, int);
#define ADD_PAGE ((add_page_fn)0x548ed0)
#define SHOW_PAGE ((show_page_fn)0x549370)
#define BUILD_OPTIONS ((void (*)(BYTE *))0x524db0) // builds the frontend's Game Options pages
#define BUILD_OPTIONS_CALL ((BYTE *)0x521249)
#define FRONTEND ((BYTE *)0x739b08)
#define FRONT_BOOK (*(BYTE **)(FRONTEND + 0x68))   // its pages; +0x148 the current one's node, page at +0x20
#define OPTIONS_PAGE (*(const char **)0x650258)    // "options"
#define OPTIONS_STATE (*(int **)0x739b50)          // 7 or 8: the Game Options update leaves Back alone
#define SELECT_ITEM ((void *(__attribute__((thiscall)) *)(void *page, void *item))0x5449c0)
// A page title as Game Options builds its own (FUN_00524db0 at 0x524e70..0x524f36).
#define GAME_ALLOC ((BYTE *(*)(int size, const char *file, int line, int flags))0x559610)
#define TEXT_BOX ((void (__attribute__((thiscall)) *)(void *))0x4500a0)
#define COLOUR ((void (__attribute__((thiscall)) *)(void *, int, int, int, int))0x41f5c0)
#define TITLE_VTABLE ((void *)0x5f749c)
#define TEXT_INIT ((void (__attribute__((thiscall)) *)(void *, int string_id))0x53f690)
#define TEXT_STYLE ((void *(__attribute__((thiscall)) *)(void *, void *style))0x540610)
#define TITLE_STYLE ((void *)0x73e550)
#define TEXT_FLAGS ((void (__attribute__((thiscall)) *)(void *, int, int))0x541cf0)

struct menu {
    void *items[16]; // per setting; NULL where the page has no row for it
    void (*game_callback)(int *event);
    void *about;            // a text item on an info page the game never shows otherwise
    const char *about_page; // that page's name
};
static struct menu front = { .about_page = "NULL" }, pause_menu = { .about_page = "VIBRATION" };

static void set_text(void *item, const char *s)
{
    wchar_t text[64];
    for (int i = 0; i < 64; i++)
        if (!(text[i] = (BYTE)s[i])) break;
    text[63] = 0;
    void **entry = (void **)(*(BYTE **)(STRINGS + 0x20) + LENT_STRING * 16);
    void *lent = *entry;
    *entry = text;
    SET_TEXT(item, LENT_STRING);
    *entry = lent;
}

static void show_value(void *item, int setting)
{
    char s[64];
    if (setting_is_link(setting)) snprintf(s, sizeof s, "%s", setting_label(setting));
    else snprintf(s, sizeof s, "%s: %s", setting_label(setting), setting_shown(setting));
    set_text(item, s);
}

static int row_of(struct menu *m, void *item)
{
    for (int i = 0; i < setting_count(); i++)
        if (item && m->items[i] == item) return i;
    return -1;
}

struct sub;
static struct sub gfx, keys;
static void sub_open(struct sub *s);
static void show_about(struct menu *m, int setting);

// Page callbacks get {item, event}: 0 highlighted, 1 left, 2 Select pressed, 3 back.
static void handle(struct menu *m, int *event, int popup_open)
{
    int i = row_of(m, (void *)event[0]);
    if (i < 0 || popup_open) {
        if (m->game_callback) m->game_callback(event);
        return;
    }
    if (event[1] == 2 && setting_is_link(i)) {
        if (m == &front) sub_open(i == setting_find("graphics") ? &gfx : &keys);
    } else if (event[1] == 2) {
        setting_step(i, 1);
        show_value(m->items[i], i);
    } else if (event[1] == 0) show_about(m, i);
}

static void show_about(struct menu *m, int setting)
{
    BYTE *info = m == &front ? FRONT_INFO : PAUSE_INFO;
    if (!m->about) return;
    set_text(m->about, setting_about(setting));
    if (info) SHOW_PAGE(info, m->about_page, 0);
}

static void front_callback(int *event) { handle(&front, event, FRONT_POPUP != NULL); }
static void pause_callback(int *event) { handle(&pause_menu, event, PAUSE_POPUP != NULL); }

static void add_rows(struct menu *m, BYTE *page, void (*callback)(int *))
{
    settings_refresh();
    for (int i = 0; i < setting_count(); i++) {
        m->items[i] = NULL;
        if (!setting_on_page(i, m == &pause_menu ? PAGE_PAUSE : PAGE_FRONT)) continue;
        BYTE *item = ADD_TEXT(page, LENT_STRING, 1);
        *(DWORD *)(item + 0x108) &= ~2u; // as the game does for its rows
        snprintf((char *)item + 4, 32, "TAZHD_%d", i);
        show_value(item, i);
        m->items[i] = item;
    }
    BYTE *owner = page; // Game Options' rows sit on an inner page; its parent gets their events
    while (owner && !*(void **)(owner + 0x110)) owner = *(BYTE **)(owner + 0x34);
    if (!owner) {
        log_line("menu: no page callback found, our rows can't change values");
        return;
    }
    log_line("menu: rows on page %p, events via %p (callback %p)", page, owner, *(void **)(owner + 0x110));
    if (*(void **)(owner + 0x110) != (void *)callback) m->game_callback = *(void **)(owner + 0x110);
    *(void **)(owner + 0x110) = callback;
}

static BYTE unused_item[0x400]; // the game names and flags the Widescreen item it gets back; nothing else

static void *__attribute__((thiscall)) options_rows(void *page, int string_id, int new_row)
{
    add_rows(&front, page, front_callback);
    return unused_item;
}

// Our rows push Exit Game down to where its "Are you sure" prompt opens, so that row is not drawn while the
// prompt is up. Text items share one method table; slot 18 draws one.
#define TEXT_DRAW ((void **)0x5f749c + 18)
static void (__attribute__((thiscall)) *draw_text)(void *item);
static void *exit_item, *exit_page;

static void __attribute__((thiscall)) text_draw(void *item)
{
    if (item != exit_item || !PAUSE_POPUP || *(void **)((BYTE *)exit_page + 0x130) != item) draw_text(item);
}

static void *__attribute__((thiscall)) pause_rows(void *page, void *exit_game, int new_row)
{
    add_rows(&pause_menu, page, pause_callback);
    if (!draw_text && *TEXT_DRAW == (void *)0x542590) patch(TEXT_DRAW, text_draw, (void **)&draw_text);
    exit_item = exit_game, exit_page = page;
    return ADD_ITEM(page, exit_game, new_row);
}

static void *__attribute__((thiscall)) front_blank(void *page, void *text, int new_row)
{
    front.about = text;
    return ADD_ITEM(page, text, new_row);
}

static void *__attribute__((thiscall)) pause_vibration(void *page, int string_id, int new_row)
{
    return pause_menu.about = ADD_TEXT(page, string_id, new_row);
}

// Pages of the frontend book opened from rows on Game Options: Graphics (setting rows) and Controls
// (Controls and Mouse Look, then one row per action, "Jump: Space": Select, then press the new key, and
// Reset to Defaults). Game Options' update keeps running while one is open; Back returns to it.
struct sub {
    const char *name, *title;
    int page, actions; // PAGE_* of its setting rows; action rows follow them
    void *page_item, *rows[24], *reset;
    int settings[16], nset, count;
};
static struct sub gfx = { .name = "TAZHD_GFX", .title = "Graphics", .page = PAGE_GFX },
                  keys = { .name = "TAZHD_KEYS", .title = "Controls", .page = PAGE_KEYS, .actions = 1 };
static struct sub *open_sub;
static int closing, saved_state;

static void sub_show(struct sub *s)
{
    char t[64];
    for (int r = 0; r < s->nset; r++) show_value(s->rows[r], s->settings[r]);
    for (int r = s->nset; r < s->count; r++) {
        controls_row_text(r - s->nset, t, sizeof t);
        set_text(s->rows[r], t);
    }
}

static void keys_show(void) { sub_show(&keys); }

static int sub_current(struct sub *s)
{
    BYTE *node = FRONT_BOOK ? *(BYTE **)(FRONT_BOOK + 0x148) : NULL, *page = node ? *(BYTE **)(node + 0x20) : NULL;
    return page && !strcmp((char *)page + 4, s->name);
}

static void sub_close(void)
{
    if (sub_current(open_sub)) SHOW_PAGE(FRONT_BOOK, OPTIONS_PAGE, 0);
    if (OPTIONS_STATE) *OPTIONS_STATE = saved_state;
    show_about(&front, setting_find(open_sub == &gfx ? "graphics" : "keys")); // its row is highlighted again
    open_sub = NULL;
    closing = 0;
}

static void sub_event(struct sub *s, int *event)
{
    if (s->actions && controls_capturing()) return;
    if (event[1] == 3) closing = 1; // after this frame's Game Options update, which would see Back too
    for (int r = 0; r < s->nset; r++)
        if ((void *)event[0] == s->rows[r] && event[1] == 0) show_about(&front, s->settings[r]);
    if (event[1] != 2) return;
    if ((void *)event[0] == s->reset) controls_reset_keys();
    for (int r = 0; r < s->count; r++)
        if ((void *)event[0] == s->rows[r]) {
            if (r < s->nset) setting_step(s->settings[r], 1);
            else controls_capture(r - s->nset, keys_show);
        }
    sub_show(s);
}

static void gfx_callback(int *event) { sub_event(&gfx, event); }
static void keys_callback(int *event) { sub_event(&keys, event); }

static void build_sub(BYTE *frontend, struct sub *s, void (*callback)(int *))
{
    BYTE *page = ADD_PAGE(*(BYTE **)(frontend + 0x68), s->name, 0, 0, 0);
    if (!page) return;
    *(DWORD *)(page + 0x124) |= 1;           // as Game Options sets its page up (FUN_00547220, FUN_005472b0)
    *(DWORD *)(page + 0x124) = (*(DWORD *)(page + 0x124) & ~0x3f00u) | 0x800;
    // The Controls list fills the page and its first row already names it.
    BYTE *title = s == &keys ? NULL : GAME_ALLOC(0x38c, "taz-hd", 0, 0x1001);
    if (title) {
        TEXT_BOX(title);
        for (int i = 0; i < 2; i++) COLOUR(title + 0x380 + i * 4, 0xff, 0, 0xff, 0xff);
        *(void **)title = TITLE_VTABLE;
        TEXT_INIT(title, LENT_STRING);
        set_text(title, s->title);
        ADD_ITEM(page, title, 0);
        TEXT_STYLE(title, TITLE_STYLE);
        ((void *(__attribute__((thiscall)) *)(void *, int))(*(void ***)title)[0x6c / 4])(title, 0x80);
        TEXT_FLAGS(title, 0, 0);
    }
    settings_refresh();
    s->nset = 0;
    for (int i = 0; i < setting_count() && s->nset < 16; i++)
        if (setting_on_page(i, s->page)) s->settings[s->nset++] = i;
    s->count = s->nset + (s->actions ? controls_row_count() : 0);
    if (s->count > 23) s->count = 23;
    for (int r = 0; r < s->count + s->actions; r++) {
        BYTE *item = ADD_TEXT(page, LENT_STRING, 1);
        *(DWORD *)(item + 0x108) &= ~2u;
        snprintf((char *)item + 4, 32, "%s%d", s->name, r);
        if (r < s->count) s->rows[r] = item;
        else set_text(s->reset = item, "Reset to Defaults");
    }
    sub_show(s);
    *(void **)(page + 0x110) = callback;
    s->page_item = page;
    log_line("menu: %s page %p", s->title, page);
}

static void __cdecl build_options(BYTE *frontend)
{
    BUILD_OPTIONS(frontend);
    build_sub(frontend, &gfx, gfx_callback);
    build_sub(frontend, &keys, keys_callback);
}

static void sub_open(struct sub *s)
{
    if (open_sub || !OPTIONS_STATE || !s->page_item) return;
    saved_state = *OPTIONS_STATE;
    *OPTIONS_STATE = 7;
    SHOW_PAGE(FRONT_BOOK, s->name, 0);
    SELECT_ITEM(s->page_item, s->rows[0]);
    open_sub = s;
    sub_show(s);
}

// Per frame, after the game's update: Back was pressed, or something else changed the page (the idle demo).
void menu_frame(void)
{
    if (open_sub && (closing || !sub_current(open_sub))) sub_close();
}

void menu_patch(void)
{
    if (!redirect_call(WIDESCREEN_ROW, (void *)ADD_TEXT, options_rows) || !redirect_call(EXIT_ROW, (void *)ADD_ITEM, pause_rows))
        log_line("menu: unexpected code, our settings are only in taz-hd.ini");
    else if (!redirect_call(FRONT_BLANK, (void *)ADD_ITEM, front_blank) || !redirect_call(PAUSE_VIBRATION, (void *)ADD_TEXT, pause_vibration))
        log_line("menu: unexpected code, no descriptions under our rows");
    if (!redirect_call(BUILD_OPTIONS_CALL, (void *)BUILD_OPTIONS, build_options))
        log_line("menu: unexpected code, no Graphics or Controls page");
}
