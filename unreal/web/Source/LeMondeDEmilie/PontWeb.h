// Liaison entre le jeu et la page qui l'entoure (export navigateur) : le panneau du jeu en ligne vit dans la page (emilie-pont.js).
#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "PontWeb.generated.h"

UCLASS()
class LEMONDEDEMILIE_API UPontWeb : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Charge la page de liaison ; ensuite PontLit rend ses messages */
	UFUNCTION(BlueprintCallable, Category = "Emilie") static void PontOuvre();
	/** Execute une ligne de JavaScript dans la page de liaison */
	UFUNCTION(BlueprintCallable, Category = "Emilie") static void PontDit(const FString& Js);
	/** Montre ou cache le panneau */
	UFUNCTION(BlueprintCallable, Category = "Emilie") static void PontMontre(bool bGrand);
	/** Messages arrives depuis le dernier appel */
	UFUNCTION(BlueprintCallable, Category = "Emilie") static TArray<FString> PontLit();
};