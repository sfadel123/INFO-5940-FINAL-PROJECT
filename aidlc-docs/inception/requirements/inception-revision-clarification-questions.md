# Inception Revision — Proposed Changes

- Status: Narrative response received through the meeting-note attachment; copied verbatim below. No A/B/X choice is invented for RC1. RC2–RC13 are now answered; continue with [RF1–RF8](inception-revision-follow-up-questions.md). Do not repeat the notes.
- Construction remains on hold. This question gathers scope and is not an approval gate.

## Why this follow-up is needed

Your R1 answer says your group has discussed large adjustments. It does not yet describe what should change. Your original answer is preserved in [R1](inception-revision-questions.md) and in the audit.

## Question RC1

What specific additions, changes or removals did your group discuss?

A) Our proposed changes are agreed within the team. After the answer tag, list them and briefly describe what the traveler should be able to do differently.

B) We have a mixture of agreed changes and ideas still under consideration. After the answer tag, list both groups and label which items are agreed and which need discussion.

X) Other (describe your proposed changes and their decision status after the answer tag).

~~~~text
[Answer]:
LLM Conversational Interview Strategy
Rather than following a predetermined questionnaire, the LLM will conduct an adaptive, conversational interview through either typed chat or voice interaction. The LLM will use the user's existing profile as a starting point and dynamically adjust its questions based on previous responses.
The LLM will:
Interpret natural language responses to identify both explicit and implicit travel preferences.
Ask personalized follow-up questions when preferences are ambiguous or require further clarification.
Skip questions when the user has already provided relevant information.
Identify conflicting preferences and help users navigate trade-offs.
Differentiate between permanent travel preferences and preferences specific to the current trip.
Distinguish between strict requirements, such as accessibility needs and budget limits, and flexible preferences.
Allow users to provide multiple pieces of information in a single response.
Summarize its understanding of the user's preferences before generating an itinerary, allowing users to correct any inaccurate assumptions.
Over time, the LLM will incorporate previous trips, saved activities, ratings, and user feedback to reduce the number of questions required and improve personalization.

LLM Web-Search Strategies 
Search different types of sources
Different sources serve different purposes. Your AI should intentionally search across them rather than relying on the first few Google results.
Source
Information to extract
Google Maps / Places API
Location, reviews, opening hours, pricing
Reddit
Local opinions, hidden gems, overrated attractions
TikTok / Instagram
Trending experiences, atmosphere, visual appeal
Local newspapers
New openings, seasonal activities, local events
Local lifestyle publications
Curated recommendations and unique experiences
Eventbrite / Meetup
Workshops, classes, pop-ups, community events
Official venue websites
Pricing, availability, reservations
Municipal websites
Public events, markets, festivals
Local tourism boards
Seasonal activities and cultural experiences
Independent travel blogs
Niche experiences and detailed recommendations





Generate highly specific search queries
The AI should translate user preferences into multiple targeted search queries.
Search in the local language
Use neighborhood level searches (instead of NYC, do West Village)
Two steps in AI workflow -
Discovery to find activities (Reddit, social media, local blogs, event listings)
Verification of activities (dates, official websites, google maps, booking platforms, event organizers)
Personalized scoring system on scale of 0 to 100
Personal interest alignment
Local authenticity
Budget alignment
Geographic convenience 
Source reliability 
Review quality
Uniqueness 
Prioritize information freshness


Information
Suggested verification
Historical landmarks
Infrequent
Restaurant recommendations
Within recent months
New openings
Within recent weeks
Pop-ups and exhibitions
Specific trip dates
Opening hours
Current official information
Ticket availability
At time of planning or booking
Weather
Shortly before and during the trip
Transportation disruptions
During the trip



New features: 
Scrape photos/videos from online of the places from tiktok/instagram
Voice option to communicate with LLM via voice-based interview within the chat box
LLM will gather relevant information through web search 
Connecting to g-cal
Dynamic itinerary adjustments
Near-me feed. Feed of local posts adjusts as you move within a 10-mile radius 
User can adjust radius setting for near-me to be closer or further 
monthly/yearly wrapped 
Change currency, language, temperature (degrees C, degrees F)

Profile survey format:
Name
Email / username & password set up (verification code to your email)
Birthday
Gender
Male 
Female 
Optional gender 
Dietary restrictions
Filter restaurants and activities 
Accessibility requirements
Interests (check all boxes that apply, limit to top 5)
Art 
Food 
Museums 
Local culture & traditions
Festivals/ concerts
Local markets & street fairs
Literature
Plays
Music  
Outdoor
Shopping 
Site seeing 
Sports
Workshop/ hands-on experiences
Nightlife / bars
Self-care
Other, describe 
Dislikes
Art 
Food 
Museums 
Local culture & traditions
Festivals/ concerts
Local markets & street fairs
Plays
Music 
Outdoor
Shopping 
Site seeing 
Sports
Workshop/ hands-on experiences
Nightlife / bars
Self-care
Other, describe 
Describe your perfect travel experience/day.
AI categorizes it on underlying theme:
Energy level /pace 
Mood 
Social intensity 
Aesthetic preferences 
Users are able to edit their preferences on their account by asking the chatbot at anytime or go into their account settings themselves and change their preferences 
Specific Trip (LLM will adapt these questions as it sees fit, but this is the baseline information it knows it should extract from the user one way or another before creating an itinerary)
Starts by asking user if they want to either interact by a typed chat or by voice 
Destination 
If they have lodging booked 
Next (give option to skip questions): 
Type of trip (ex: romantic getaway, college spring break, family vacation, etc.)
Trip dates (maximum of 10 days)
Time of arrival/departure
Number of people
Type of crowd? Family? Friends?
Budget for activities, budget for lodging (if lodging is already reserved by user, user must input it themselves), budget for food
Are you a budget friendly traveler, luxury, or mid-tier? 
Any booked reservations already? 
Any must see attractions
Transportation preferences
Tourist preferences 
(iconic attractions, hidden gems, mix of both)
Radius of activities from hotel (or best hotel options based on budget if not previously booked)
How frequently within a day do you want activities?
Fast-paced all day activities? Or built in free time for leisure exploring?
Summarizes trip details before generating itinerary 
Asks if looks correct 
Option to change/keep
Asks follow up questions 
If already has lodging: Produces day-by-day itinerary based off of lodging location (with pricing/totals, dates/times, party number) and interactive map  with symbols for each type of activity, automated itineraries based on different hotel options 
If no lodging: Produces day-by-day itinerary, hotel recommendations, and an interactive map with symbols representing chosen lodging and each type of activity; automated itineraries based on different hotel options 
User can either approve or ask for tweaks / changes
AI does the math on splits budget/payments amongst friends, option to share trip and add to itinerary 
Ask for any tweaks to recommendations/ which options you want to book  
Approve 
Gives links to each item needed to book, check off like a checklist 
Generate an option to export to calendar 
Upon Arrival:
Near-me feed generation - videos, pictures, etc
Option to switch out activity with previous on calendar
Favorite option - contribute to personalization 
Review each recommended experience (so AI can better recommend next trip)
After Trip:
Asks user in the chat to rate each itinerary item out of 5 stars
Asks user in the chat open ended questions on the user's experience. (Ex: “How was the pacing of itinerary items recommended?”, “Were the activities personalized enough? Were any too touristy or inauthentic?”)
Takes feedback into account for further personalization/recommendations
~~~~

Brief meeting notes or bullets are enough; you can also paste them in chat for verbatim recording. Include additions, changes and removals if applicable. Describe the desired user experience and why it helps. Mention any changes to the preference conversation, the way local information is found, or existing constraints if your team discussed those. You do not need to design the technical solution.

No choice, feature or permission is inferred from an incomplete answer. Once the changes are described, I will assess their impact, ask only the necessary follow-up questions, and prepare revisions for the required reviews.

See the [revision plan](../plans/inception-revision-plan.md) for the current status.

## Attachment receipt

Recorded at 2026-12-08T15:59:36Z. The user supplied “New meeting notes” with the attached text as the response. The full source hash and input are preserved in [meeting notes](inception-revision-meeting-notes.md) and audit.md. Copying the text here does not select A, B or X. The proposed changes are received; their priorities and unresolved policies are covered by the new questions.
