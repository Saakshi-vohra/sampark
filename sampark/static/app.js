const app = Vue.createApp({
    data() {
        return {
            showRegister: false,

            form: {
                name: "",
                email: "",
                college: "",
                phone: "",
                password: ""
            }
        }
    },

    methods: {
        async submitForm() {
            const res = await fetch("/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(this.form)
            });

            const data = await res.json();
            alert(data.message);
        },

        async loginWithNFC() {
            if ("NDEFReader" in window === false) {
                alert("NFC not supported in this browser");
                return;
            }

            try {
                const reader = new NDEFReader();
                await reader.scan();

                reader.onreading = async event => {
                    let tagId = event.serialNumber;

                    // Send tag ID to backend
                    const res = await fetch("/login_nfc", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ tagId })
                    });

                    const data = await res.json();
                    alert(data.message);
                };

            } catch (error) {
                alert("NFC error: " + error);
            }
        }
    }
});

app.mount("#app");
