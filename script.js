const legalForm = document.getElementById("legalForm");
const concernInput = document.getElementById("concern");
const resultBox = document.getElementById("result");

legalForm.addEventListener("submit", function (event) {
    event.preventDefault();

    const concern = concernInput.value.trim();

    if (concern === "") {
        resultBox.textContent = "Please describe your legal concern.";
        resultBox.classList.add("show");
        return;
    }

    const category = identifyCategory(concern);

    resultBox.innerHTML = `
        <h3>Possible Legal Issue: ${category}</h3>
        <p>This is a preliminary demo classification, not legal advice.</p>
        <p>Next, we will connect this result to our Django backend
        and lawyer recommendation database.</p>
    `;

    resultBox.classList.add("show");
});

function identifyCategory(text) {
    const concern = text.toLowerCase();

    if (
        concern.includes("salary") ||
        concern.includes("employer") ||
        concern.includes("job") ||
        concern.includes("workplace")
    ) {
        return "Employment Issue";
    }

    if (
        concern.includes("landlord") ||
        concern.includes("rent") ||
        concern.includes("property") ||
        concern.includes("house")
    ) {
        return "Property / Rental Issue";
    }

    if (
        concern.includes("refund") ||
        concern.includes("product") ||
        concern.includes("consumer") ||
        concern.includes("purchase")
    ) {
        return "Consumer Issue";
    }

    if (
        concern.includes("divorce") ||
        concern.includes("marriage") ||
        concern.includes("family")
    ) {
        return "Family Issue";
    }

    if (
        concern.includes("fraud") ||
        concern.includes("hacked") ||
        concern.includes("cyber") ||
        concern.includes("online scam")
    ) {
        return "Cybercrime / Fraud Issue";
    }

    return "Other / Needs Further Review";
}
