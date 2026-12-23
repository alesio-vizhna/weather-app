const $ = (id) => document.getElementById(id);
const form = $("search");
const button = form.querySelector("button");
let shownCity = null; // η πόλη που φαίνεται τώρα στη σελίδα

const show = (value, suffix = "") => (value == null ? "—" : `${value}${suffix}`);
const degrees = (value) => (value == null ? "—" : `${Math.round(value)}°`);

function skyFor(w) {
  if (["Rain", "Drizzle", "Thunderstorm"].includes(w.condition)) return "rain";
  if (w.is_night) return "night";
  if (w.condition === "Snow") return "snow";
  return w.condition === "Clear" ? "clear" : "clouds";
}

// Βάζει τον ήλιο πάνω στο τόξο: 0 = ανατολή (αριστερά), 1 = δύση (δεξιά).
function placeSun(progress) {
  const isUp = progress != null && progress >= 0 && progress <= 1;
  $("sun-dot").style.display = isUp ? "" : "none";
  if (!isUp) return;
  const angle = Math.PI * (1 - progress);
  $("sun-dot").setAttribute("cx", 200 + 180 * Math.cos(angle));
  $("sun-dot").setAttribute("cy", 110 - 95 * Math.sin(angle));
}

function render(w) {
  // textContent και όχι innerHTML: ό,τι έρθει από έξω εμφανίζεται ως απλό κείμενο.
  $("place").textContent = [w.city, w.country].filter(Boolean).join(", ");
  $("time").textContent = w.local_time ? `Μέτρηση στις ${w.local_time}, τοπική ώρα` : "";
  $("temp").textContent = degrees(w.temp);
  $("description").textContent = show(w.description);
  $("range").textContent =
    `Αίσθηση ${degrees(w.feels_like)}, από ${degrees(w.temp_min)} έως ${degrees(w.temp_max)}`;
  $("sunrise").textContent = show(w.sunrise);
  $("sunset").textContent = show(w.sunset);
  $("wind").textContent = `${show(w.wind_speed)} ${w.wind_unit} ${w.wind_direction}`;
  $("humidity").textContent = show(w.humidity, "%");
  $("pressure").textContent = show(w.pressure, " hPa");
  placeSun(w.sun_progress);
  document.body.dataset.sky = skyFor(w);
}

async function load(city) {
  const units = form.elements.units.value;
  const controls = [button, ...form.elements.units];
  controls.forEach((c) => (c.disabled = true));
  $("status").textContent = "Φόρτωση…";
  try {
    const response = await fetch(`/api/weather?${new URLSearchParams({ city, units })}`);
    const body = await response.json();
    if (!response.ok) throw new Error(body.error);
    render(body);
    shownCity = city;
    $("result").hidden = false;
    $("status").textContent = "";
  } catch (error) {
    shownCity = null;
    $("result").hidden = true;
    // TypeError = δεν απάντησε καθόλου ο server.
    $("status").textContent = error instanceof TypeError
      ? "Ο server δεν απαντάει. Τρέχει ακόμα το app.py;"
      : error.message;
  } finally {
    controls.forEach((c) => (c.disabled = false));
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const city = $("city").value.trim();
  if (city) load(city);
});

form.elements.units.forEach((radio) =>
  radio.addEventListener("change", () => shownCity && load(shownCity)));
