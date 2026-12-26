#include "PontWeb.h"
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include <emscripten/threading.h>
#endif

static bool GPontOuvert = false;

void UPontWeb::PontOuvre()
{
	GPontOuvert = true;
#ifdef __EMSCRIPTEN__
	MAIN_THREAD_EM_ASM({ if (globalThis["emiliePont"]) { globalThis["emiliePont"]["charge"](); } });
#endif
}

void UPontWeb::PontDit(const FString& Js)
{
	if (!GPontOuvert) { return; }
#ifdef __EMSCRIPTEN__
	const FTCHARToUTF8 Texte(*Js);
	MAIN_THREAD_EM_ASM({ if (globalThis["emiliePont"]) { globalThis["emiliePont"]["appelle"](UTF8ToString(Number($0))); } }, Texte.Get());
#endif
}

void UPontWeb::PontMontre(bool bGrand)
{
	if (!GPontOuvert) { return; }
#ifdef __EMSCRIPTEN__
	MAIN_THREAD_EM_ASM({ if (globalThis["emiliePont"]) { globalThis["emiliePont"]["montre"]($0 !== 0); } }, bGrand ? 1 : 0);
#endif
}

TArray<FString> UPontWeb::PontLit()
{
	TArray<FString> Lignes;
	if (!GPontOuvert) { return Lignes; }
#ifdef __EMSCRIPTEN__
	static TArray<uint8> Tampon;
	if (Tampon.Num() == 0) { Tampon.SetNumZeroed(262144); }
	const int32 N = MAIN_THREAD_EM_ASM_INT({
		if (!globalThis["emiliePont"]) { return 0; }
		var Octets = globalThis["emiliePont"]["vide"]($1);
		if (Octets.length) { HEAPU8.set(Octets, Number($0)); }
		return Octets.length;
	}, Tampon.GetData(), Tampon.Num());
	if (N > 0)
	{
		const FUTF8ToTCHAR Texte(reinterpret_cast<const ANSICHAR*>(Tampon.GetData()), N);
		FString(Texte.Length(), Texte.Get()).ParseIntoArray(Lignes, TEXT("\n"), true);
	}
#endif
	return Lignes;
}