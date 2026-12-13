// The game's Direct3D 8 calls run on Direct3D 9 through the vendored d3d8to9.
#include "d3d8to9.hpp"

extern "C" void log_line(const char *, ...);

static auto bundled_dxvk() -> decltype(&Direct3DCreate9)
{
    // Respect an app-local wrapper and let Proton use its own DXVK.
    bool wine = GetProcAddress(GetModuleHandleW(L"ntdll.dll"), "wine_get_version") != nullptr;
    if (GetFileAttributesW(L"d3d9.dll") != INVALID_FILE_ATTRIBUTES ||
        !GetPrivateProfileIntW(L"taz-hd", L"dxvk", !wine, L".\\taz-hd.ini")) return nullptr;
    const WCHAR path[] = L".\\taz-hd\\dxvk\\dxvk-d3d9.dll";
    if (GetFileAttributesW(path) == INVALID_FILE_ATTRIBUTES) return nullptr;
    HMODULE dll = LoadLibraryW(path);
    auto create = dll ? reinterpret_cast<decltype(&Direct3DCreate9)>(GetProcAddress(dll, "Direct3DCreate9")) : nullptr;
    if (!create) log_line("DXVK load failed (%lu), using default D3D9", GetLastError());
    return create;
}

extern "C" IDirect3D8 *d3d8to9_create(int in_game)
{
    static auto create = in_game ? bundled_dxvk() : nullptr;
    IDirect3D9 *d3d = create ? create(D3D_SDK_VERSION) : nullptr;
    if (create && (!d3d || !d3d->GetAdapterCount())) {
        if (d3d) d3d->Release();
        d3d = nullptr;
        create = nullptr;
        log_line("DXVK found no usable adapter, using default D3D9");
    }
    if (!d3d) d3d = Direct3DCreate9(D3D_SDK_VERSION);
    D3DADAPTER_IDENTIFIER9 id = {};
    if (in_game && d3d && SUCCEEDED(d3d->GetAdapterIdentifier(0, 0, &id)))
        log_line("renderer: %s, adapter 0: %s", create ? "bundled DXVK" : "default D3D9", id.Description);
    return d3d ? new Direct3D8(d3d) : nullptr;
}

extern "C" IDirect3DDevice9 *d3d9_device(IDirect3DDevice8 *dev)
{
    return static_cast<Direct3DDevice8 *>(dev)->GetProxyInterface();
}

extern "C" IDirect3DVertexBuffer9 *d3d9_vb(IDirect3DVertexBuffer8 *vb)
{
    return static_cast<Direct3DVertexBuffer8 *>(vb)->GetProxyInterface();
}

extern "C" IDirect3DIndexBuffer9 *d3d9_ib(IDirect3DIndexBuffer8 *ib)
{
    return static_cast<Direct3DIndexBuffer8 *>(ib)->GetProxyInterface();
}

extern "C" IDirect3DTexture9 *d3d9_texture(IDirect3DTexture8 *t)
{
    return t ? static_cast<Direct3DTexture8 *>(t)->GetProxyInterface() : nullptr;
}
