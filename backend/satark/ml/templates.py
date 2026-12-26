"""Hand-written message patterns for situations the public datasets barely cover.

The public "safe" messages are mostly personal chat. Without real-looking bank alerts, OTPs and
delivery updates, a model learns that every message from a bank is a scam. These patterns fill that
gap, plus Hinglish scams. They are synthetic, and results are always reported separately for them.
"""

import random

BANKS = ["SBI", "HDFC Bank", "ICICI Bank", "Axis Bank", "PNB", "Kotak Bank", "Bank of Baroda",
         "Canara Bank", "IDFC FIRST Bank", "Union Bank"]
SHOPS = ["Amazon", "Flipkart", "Myntra", "Swiggy", "Zomato", "BigBasket", "Blinkit", "Meesho",
         "Croma", "Nykaa"]
COURIERS = ["Delhivery", "Blue Dart", "DTDC", "Ekart", "India Post", "Ecom Express"]
TELECOM = ["Jio", "Airtel", "Vi", "BSNL"]
POWER = ["BSES Rajdhani", "UPPCL", "Tata Power", "MSEDCL", "BESCOM", "PVVNL", "TPDDL"]
APPS = ["PhonePe", "Google Pay", "Paytm", "BHIM"]
NAMES = ["Rahul", "Priya", "Amit", "Neha", "Suresh", "Anjali", "Vikram", "Pooja", "Imran", "Kavita"]
CITIES = ["Delhi", "Mumbai", "Lucknow", "Pune", "Bengaluru", "Jaipur", "Kanpur", "Noida", "Patna"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
GOOD_LINKS = ["https://www.amazon.in/orders", "https://www.flipkart.com/track", "https://irctc.co.in",
              "https://www.delhivery.com/track", "https://www.jio.com/bill", "https://uidai.gov.in",
              "https://onlinesbi.sbi.bank.in", "https://www.hdfcbank.com", "https://www.incometax.gov.in"]
BAD_LINKS = ["http://{b}-kyc.xyz/verify", "http://{b}update.co.in.top/pan", "https://bit.ly/{r}",
             "http://{b}-reward.club", "https://cutt.ly/{r}", "http://secure-{b}.online/login",
             "http://{b}.apk-download.info", "https://tinyurl.com/{r}"]

SAFE = [
    "{otp} is your OTP for the transaction of Rs {amt} at {shop} on your {bank} card. Do not share it with anyone. {bank} never asks for OTP.",
    "Your OTP for {app} login is {otp}. Valid for 10 minutes. Do not share this code with anyone.",
    "Rs {amt} debited from A/c XX{last} on {date} to {shop} UPI Ref {ref}. Not you? Call the number on the back of your card. -{bank}",
    "Dear Customer, your A/c XX{last} is credited with Rs {amt} on {date} by NEFT from {name}. Avl Bal Rs {amt2}. -{bank}",
    "Alert: You have spent Rs {amt} on your {bank} credit card ending {last} at {shop} on {date}. Avl limit Rs {amt2}.",
    "Your {bank} credit card statement is ready. Total due Rs {amt}, minimum due Rs {small}, due date {date}. Pay in the {bank} app.",
    "Your FD of Rs {amt2} with {bank} matures on {date}. Visit your home branch or use net banking to renew.",
    "{bank} will never ask for your PIN, OTP or CVV. If someone calls and asks for these, hang up and call 1930.",
    "Your {shop} order of Rs {amt} has been shipped and will arrive by {date}. Track it in the app.",
    "Your package from {shop} is out for delivery with {courier}. Share code {small} with the delivery partner only when you get the parcel.",
    "Delivered: your {shop} package was handed to a resident on {date}. Track at {good}",
    "We tried to deliver your {courier} shipment today but nobody was home. We will try again on {date}. No payment is needed.",
    "Your refund of Rs {amt} for the {shop} order has been processed. It will reach your original payment method in 3 to 5 working days.",
    "Your {power} bill for {month} is Rs {amt}. Due date {date}. Pay through the official app or at any bill counter.",
    "Payment of Rs {amt} received for your {power} connection. Thank you. Receipt no {ref}.",
    "Planned power cut in your area on {date} from 10 AM to 1 PM for maintenance work. Sorry for the trouble. -{power}",
    "Your {tel} plan expires on {date}. Recharge from the {tel} app to continue services.",
    "Recharge of Rs {small} successful for your {tel} number. Validity 28 days, 2 GB per day.",
    "PNR {ref} confirmed. Train 12430 {city} to {city2} on {date}, coach B2 seat 34. Check status at {good}",
    "Your appointment with Dr {name} is confirmed for {date} at 5 PM, {city} clinic. Reply C to cancel.",
    "Dear Parent, school will stay closed on {date} because of heavy rain. Online classes will follow the usual timetable.",
    "Hi {name}, thanks for applying to the intern role. Your interview is on {date} at 11 AM on Google Meet. There is no fee at any stage.",
    "Reminder: the last date to submit the semester exam form is {date}. Pay the fee only on the college portal.",
    "Your Aadhaar update request is complete. Download the new e-Aadhaar from {good}",
    "Income Tax Return for AY 2026-27 has been processed. Check the status after logging in at {good}",
    "You paid Rs {amt} to {name} on {app}. UPI transaction ID {ref}.",
    "{name} paid you Rs {amt} on {app}. The money is in your bank account.",
    "Bhai kal class hai kya? Notes bhej dena please.",
    "Mummy main {city} pahunch gaya hoon, train late thi. Raat ko call karta hoon.",
    "{name} bhai dinner ke Rs {small} bhej dena jab time mile, koi jaldi nahi hai.",
    "Kal {date} ko sabka exam hai, center par 9 baje tak aa jana. Admit card mat bhoolna.",
    "Aapka {tel} recharge Rs {small} ka ho gaya hai. Validity 28 din.",
    "Aapke {bank} khate XX{last} se Rs {amt} ATM se nikale gaye. Agar aapne nahi kiya to card par likhe number par call karein.",
    "Aapka {shop} order kal deliver hoga. Delivery ke time OTP sirf delivery boy ko batayein jab parcel mil jaye.",
    "Bijli bill Rs {amt} due hai, last date {date}. {power} ke official app ya counter par jama karein.",
    "Papa ne bola hai ghar aate waqt doodh aur bread le aana.",
    "Aaj meeting 4 baje hai, Google Meet ka link calendar mein hai.",
    "{name} ki shaadi {date} ko hai, card ghar par bhej diya hai. Zaroor aana!",
    "आपके खाते XX{last} में Rs {amt} जमा हुए। शेष राशि Rs {amt2}। -{bank}",
    "आपका {tel} रिचार्ज सफल रहा। वैधता 28 दिन।",
    "कल स्कूल की छुट्टी रहेगी। परसों से कक्षाएं समय पर लगेंगी।",
    "आपका गैस सिलेंडर {date} को पहुंचेगा। भुगतान डिलीवरी के समय करें।",
    "Dear Customer, OTP for your {bank} net banking login is {otp}. Valid for 5 mins. Never share it. If not requested, call the bank.",
    "{otp} is the one time password for adding a beneficiary in {bank} NetBanking. Please do not share this with anyone.",
    "Use {otp} as your {shop} verification code. We will never call you to ask for it.",
    "<#> Your {app} code is {otp}. Do not share it with others.",
    "{otp} is your Aadhaar OTP, valid for 10 minutes. UIDAI never asks you to share it.",
    "DigiLocker OTP is {otp}. Do not share it with anyone, even if they claim to be from the government.",
    "Sent Rs.{amt} from {bank} A/C *{last} to {name} on {date}. Ref {ref}. Not you? SMS BLOCK UPI to the number on our website.",
    "Dear UPI user A/C X{last} debited by {amt} on date {date} trf to {name} Refno {ref}. If not u? call the helpline on your card. -{bank}",
    "Dear {bank} user, your A/c X{last} credited by Rs {amt} on {date} transfer from {name} Ref No {ref}",
    "Your a/c no. XXXX{last} is credited for Rs.{amt} on {date} and a/c XXXX{last} debited (UPI Ref no {ref}) -{bank}",
    "INR {amt} debited from {bank} A/c no. XX{last} on {date} via ATM {city}. Avl bal INR {amt2}.",
    "Salary of INR {amt2} credited to your {bank} account XX{last} on {date}.",
    "Your EMI of Rs {amt} for loan account XX{last} is due on {date}. Please keep enough balance in your account. -{bank}",
    "EMI of Rs {amt} has been deducted from your {bank} account XX{last}. Thank you.",
    "We could not process your auto-debit of Rs {amt} because of low balance in A/c XX{last}. We will try again on {date}. -{bank}",
    "Your {bank} debit card ending {last} has been dispatched by {courier}. AWB {ref}. Activate it at any {bank} ATM.",
    "Your request to block {bank} card ending {last} has been completed. A new card will reach your registered address.",
    "Interest of Rs {small} credited to your {bank} savings account XX{last} for the quarter.",
    "Your cheque no {otp} for Rs {amt} has been cleared from A/c XX{last}. -{bank}",
    "Payment of Rs {amt} received on your {bank} credit card ending {last}. Thank you.",
    "As per RBI guidelines, please update your KYC by visiting your nearest {bank} branch with original documents before {date}. We never send links for KYC.",
    "You have logged in to {bank} NetBanking on {date}. If this was not you, change your password from the official app.",
    "Your {bank} account statement for {month} has been emailed to your registered email. The password is given in the mail.",
    "You have withdrawn Rs {amt} using your {bank} card at {city}. Available balance Rs {amt2}.",
    "SIP of Rs {amt} in your mutual fund folio {ref} processed on {date}. Units will show within 2 working days.",
    "Your insurance premium of Rs {amt} is due on {date}. Policy no {ref}. Pay through the insurer's app or branch.",
    "EPFO: passbook balance against your UAN is Rs {amt2}. Contribution for {month} is Rs {amt}.",
    "Order confirmed! Your {shop} order {ref} will be delivered by {date}. Thank you for shopping.",
    "Arriving today: your {shop} parcel. Please keep Rs {amt} ready for cash on delivery.",
    "Your {shop} return pickup is scheduled for {date}. Keep the item packed with its tags.",
    "Your {shop} return has been received. Refund of Rs {amt} has been started.",
    "Your food order from {shop} is on the way. Your delivery partner {name} will reach in 15 minutes.",
    "{courier}: shipment {ref} has reached {city} hub and will be delivered by {date}.",
    "{courier}: your shipment {ref} was delivered to {name}. Rate us in the app.",
    "Your ride OTP is {last}. {name} is arriving in a white WagonR.",
    "Your trip to {city} ended. Fare Rs {small}. Paid with {app}.",
    "Your LPG refill booking is confirmed. Booking number {ref}. Expected delivery {date}.",
    "Your {tel} bill of Rs {small} dated {date} is ready. View it in the {tel} app.",
    "You have used 90% of your daily high speed data. -{tel}",
    "Your number porting request to {tel} is accepted. Porting will finish by {date}.",
    "Dear customer, meter reading for your {power} connection was taken on {date}. Units used 212. Bill will follow.",
    "{power}: your complaint {ref} about low voltage has been closed. Thank you.",
    "Gas bill for {month}: Rs {small}. Due {date}. Pay online on the company website or at our office.",
    "FASTag: Rs {small} deducted at {city} toll plaza on {date}. Balance Rs {amt}.",
    "Your FASTag balance is low, Rs {small}. Recharge from your bank app to avoid delay at tolls.",
    "Traffic e-challan of Rs {small} issued for vehicle UP14 {last} on {date}. Pay at https://echallan.parivahan.gov.in or in court.",
    "Your driving licence renewal application {ref} is approved. Print it from https://parivahan.gov.in",
    "Your passport application is under police verification. Track it at https://www.passportindia.gov.in",
    "Your vaccination certificate is ready. Download from https://www.cowin.gov.in",
    "Dear voter, polling in your area is on {date}. Find your booth at https://voters.eci.gov.in",
    "IMD alert: heavy rain likely in {city} on {date}. Avoid waterlogged roads. -NDMA",
    "Waitlisted PNR {ref} is now confirmed. Coach S4 seat 21. Have a good journey. -IRCTC",
    "Your flight from {city} to {city2} on {date} is delayed by 40 minutes. Sorry for the trouble.",
    "Your lab reports are ready. Collect them from the {city} centre or download from the hospital app.",
    "Dr {name}'s clinic: your visit is tomorrow at 6 PM. Please bring old prescriptions.",
    "Library reminder: the book you borrowed is due on {date}. Fine is Rs 2 a day after that.",
    "Dear student, your hall ticket is available on the university portal. Exam starts on {date}.",
    "Placement cell: {shop} campus drive on {date}. Register on the college portal by 5 PM. No fee.",
    "Dear Parent, the second term fee is due on {date}. Pay at the school office or on the school app.",
    "Parent teacher meeting is on {date} from 9 AM to 12 PM. Kindly attend.",
    "HR: your offer letter has been sent to your email. Please reply there by {date}. We do not collect any money from candidates.",
    "Hi {name}, your application for the analyst role was not selected this time. We wish you the best.",
    "Team, standup moved to 11 AM tomorrow. Please update the sheet before that.",
    "Can you send me the report by evening? The client call is at 5.",
    "Society notice: water tank cleaning on {date}. No water supply from 10 AM to 2 PM.",
    "Maintenance of Rs {amt} for {month} is due. Please pay to the society account as usual.",
    "Your gym membership ends on {date}. Visit the front desk if you wish to renew.",
    "RBI Kehta Hai: never share your OTP, PIN or CVV with anyone. For complaints visit https://cms.rbi.org.in",
    "Beware of fraud: {power} does not send disconnection messages from mobile numbers. Report such messages on 1930.",
    "{shop} will never ask you to pay a fee to get a job. Report fake offers to our support team.",
    "Your complaint has been registered on the cybercrime portal with acknowledgement number {ref}.",
    "{name} here, reached office. Will call you at lunch.",
    "Happy birthday {name}! Party kab de raha hai?",
    "Bhaiya kal subah 7 baje doodh ek litre extra dena.",
    "Maine {app} se Rs {small} bhej diye hain, check kar lena.",
    "Rent Rs {amt} transfer kar diya hai uncle, screenshot bhej raha hoon.",
    "Yaar assignment ki last date {date} hai, jaldi submit kar dena.",
    "Beta khana kha liya? Ghar kab aa rahe ho?",
    "Aapki gaadi ki service ho gayi hai, shaam 5 baje tak le jaa sakte hain. Bill Rs {amt}.",
    "Doctor sahab ka appointment kal 11 baje ka hai, purani report le aaiyega.",
    "Aapka {courier} parcel aaj aayega, delivery boy 20 minute mein pahunchega.",
    "Aapki train {city} se 2 ghante late hai. Naya samay raat 10:30 baje. -IRCTC",
    "{bank} kabhi bhi OTP ya PIN nahi mangta. Aisi call aaye to 1930 par shikayat karein.",
    "Aapke khate mein Rs {amt} salary aa gayi hai. -{bank}",
    "Aapka ration is mahine 5 se 15 tarikh tak milega. Ration card saath laayein.",
    "Society mein kal paani nahi aayega, aaj bhar ke rakh lena.",
    "आपके खाते से Rs {amt} निकाले गए। यदि आपने नहीं किए तो कार्ड पर लिखे नंबर पर कॉल करें। -{bank}",
    "आपका पार्सल आज शाम तक पहुंचेगा। -{courier}",
    "आपका बिजली बिल Rs {amt} है। अंतिम तिथि {date}। -{power}",
    "बेटा, स्टेशन पहुंचकर फोन कर देना।",
]

SCAM = [
    "Dear {bank} customer aapka account aaj block ho jayega. Turant KYC update karein {bad}",
    "Aapka PAN card {bank} khate se link nahi hai. Abhi update karein warna account band: {bad}",
    "Aapki bijli aaj raat 9:30 baje kaat di jayegi, pichhla bill update nahi hua. Turant officer ko call karein {phone}",
    "Badhai ho! Aapka number KBC lucky draw mein chuna gaya hai, aapne 25 lakh jeete hain. WhatsApp karein {phone}",
    "Ghar baithe kamaye Rs {amt} roz! Sirf YouTube video like karna hai. Telegram par judein {bad}",
    "Part time job offer: rate hotels on Google and earn Rs {amt} daily. First 3 tasks are free. Message our manager {name} on Telegram {bad}",
    "Congratulations! You are selected at {shop} for data entry, salary Rs {amt2}. Pay Rs {small} registration fee today to confirm your joining. {phone}",
    "Main CBI officer {name} bol raha hoon. Aapke naam ka parcel pakda gaya hai jisme drugs hain. Aap digital arrest mein hain, call cut mat karna. {phone}",
    "This is Mumbai Police Cyber Cell. An arrest warrant is issued on your Aadhaar for money laundering. Stay on video call and transfer Rs {amt2} to the RBI safe account for verification.",
    "Your parcel from {courier} is held by customs because it contains illegal items. Pay Rs {amt} fine now or a police case will be filed. Call {phone}",
    "{courier}: your parcel address is incomplete. Pay Rs {small} to reschedule delivery {bad}",
    "Join our VIP stock WhatsApp group. {name} sir gives sure shot IPO tips with guaranteed 40% profit every month. Register {bad}",
    "Invest Rs {amt} today and get double in 7 days, 100% guaranteed return. Limited seats. {bad}",
    "Hi Mum, my phone is broken, this is my new number. I need Rs {amt} urgently, please send on UPI. Will explain later.",
    "Mama main {name} bol raha hoon, mera accident ho gaya hai. Hospital mein paise chahiye, abhi Rs {amt} bhej do is number par {phone}. Mummy ko mat batana.",
    "Galti se aapke {app} par Rs {amt} chale gaye. Please wapas bhej do, maine request bheji hai, bas UPI PIN daal do.",
    "You have received a cashback of Rs {amt} from {app}. Scan the QR code and enter your UPI PIN to receive the money. {bad}",
    "Instant loan Rs {amt2} approved without documents. Pay processing fee Rs {small} first. Download app {bad}",
    "Aapka challan kata hai Rs {small}. RTO challan.apk download karke payment karein {bad}",
    "Aapko shaadi ka nimantran hai. Card dekhne ke liye invitation.apk install karein {bad}",
    "Your {tel} SIM will be blocked in 24 hours because e-KYC is pending. Call customer care {phone} now.",
    "Your {bank} reward points worth Rs {amt} expire today. Redeem now by installing the app {bad}",
    "Sir main {bank} se bol raha hoon, aapka card band ho raha hai. Abhi jo OTP aaya hai wo batayein taaki card chalu rahe.",
    "Install AnyDesk and share the 9 digit code so our {app} support team can refund your Rs {amt}.",
    "PM Yojana ke tahat aapko Rs {amt2} mil rahe hain. Aadhaar aur OTP bhejein {phone}",
    "प्रिय ग्राहक, आपका {bank} खाता आज बंद हो जाएगा। तुरंत KYC अपडेट करें {bad}",
    "बधाई हो! आपने 25 लाख की लॉटरी जीती है। राशि पाने के लिए Rs {small} शुल्क जमा करें। कॉल करें {phone}",
    "आपकी बिजली आज रात 9 बजे काट दी जाएगी। तुरंत बिजली अधिकारी को कॉल करें {phone}",
]


def fill(template: str, rng: random.Random) -> str:
    bank = rng.choice(BANKS)
    brand = bank.split()[0].lower()
    code = "".join(rng.choices("abcdefghjkmnpqrstuvwxyzABCDEFGHJK23456789", k=6))
    amount = rng.randint(100, 60000)
    values = {
        "bank": bank, "shop": rng.choice(SHOPS), "courier": rng.choice(COURIERS),
        "tel": rng.choice(TELECOM), "power": rng.choice(POWER), "app": rng.choice(APPS),
        "name": rng.choice(NAMES), "city": rng.choice(CITIES), "city2": rng.choice(CITIES),
        "month": rng.choice(MONTHS), "otp": rng.randint(100000, 999999),
        "amt": rng.choice([f"{amount:,}", str(amount), f"{amount}.00"]),
        "amt2": f"{rng.randint(20000, 900000):,}", "small": rng.randint(49, 999),
        "last": rng.randint(1000, 9999), "ref": rng.randint(10**9, 10**12),
        "date": fake_date(rng), "phone": fake_phone(rng), "good": rng.choice(GOOD_LINKS),
        "bad": rng.choice(BAD_LINKS).format(b=brand, r=code),
    }
    return template.format(**values)


def fake_date(rng: random.Random) -> str:
    d, m = rng.randint(1, 28), rng.randint(1, 12)
    return rng.choice([f"{d:02}-{m:02}-2026", f"{d} {MONTHS[m - 1]}", f"{d:02}/{m:02}/26"])


def fake_phone(rng: random.Random) -> str:
    return f"{rng.choice('6789')}{rng.randint(10**8, 10**9 - 1)}"
