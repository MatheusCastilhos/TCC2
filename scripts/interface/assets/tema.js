() => {

    const manterTemaClaro = () => {

        const elementos = [
            document.documentElement,
            document.body,
            ...document.querySelectorAll(
                "gradio-app, .gradio-container"
            )
        ];

        elementos.forEach(elemento => {

            if (!elemento) return;

            if (elemento.classList.contains("dark")) {
                elemento.classList.remove("dark");
            }

            elemento.style.colorScheme = "light";
        });
    };

    manterTemaClaro();

    const observer = new MutationObserver(manterTemaClaro);

    observer.observe(document.documentElement, {
        subtree: true,
        childList: true,
        attributes: true,
        attributeFilter: ["class"]
    });
}
