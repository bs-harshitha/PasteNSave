const form = document.getElementById("form");
const button =
document.getElementById("button");
// storing in the variable
const statusText = document.getElementById("status");

//detecting the download buton
form.addEventListener("submit", async (event) => {
    //async is used for await because download take some time
    //event take information about submition
    event.preventDefault();//this help to prevent referesh or reload this helps in sending to the flask
    button.disabled = true; // to prevent users clicking download button al the time
    // changing the button text
    button.textContent ="Downloading.....";
    //showing the download statis
    statusText.textContent = "Fetching your file long video take a while.";
    //* try { download operat }catch { error }{ handel error} finally {reset button*//
    try{
        const response = await fetch("/download", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                url: document.getElementById("url").value,
                type: form.elements.type.value,
            }),
        });
        if(!response.ok){
            const data = await response.json().catch(()=>({}));
            throw new Error (data.error || "the server had a problem .Check the terminal.");
        }
        const link = document.createElement("a");
    link.href = URL.createObjectURL(await response.blob());
    link.download = decodeURIComponent(response.headers.get("X-Filename") || "download");
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
    statusText.textContent = "Downloaded. Check your downloads folder.";
  } catch (error) {
    statusText.textContent = error.message;
  } finally {
    button.disabled = false;
    button.textContent = "Download";
  }
});

    

   
