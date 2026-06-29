# System Requirements and Hazard Analysis for Rev 1

**Course:** MECHTRON 4TB6  
**Project:** Group 20 - HALO  
**Date:** 2026-03-18  
**Authors:** Faraaz Ahmed, Manav Bal, Gavin Carroll, Armin Sound, Zac Velshi

# 1. Introduction

## 1.1 Purpose and Scope

The purpose of this document is to outline the system requirements for a device that monitors infant biometrics and interprets the mood of an infant via its cry. This device is intended to continuously monitor the heart rate and skin surface temperature of its user, and provide insights using these biometrics as feedback. This document provides a structured framework for the required functionality of the device, specifying the technical and environmental constraints to ensure the system meets performance and safety expectations under expected conditions. By outlining these requirements, this document guides the development and verification of a device that performs accurately in a safe manner.

The scope of this document includes all the system-level requirements necessary to achieve the goals of this device. It details requirements and constraints for the hardware and software integration of the system. The scope of this document additionally includes requirements for safe implementation and undesired event handling to mitigate risks associated with the system to ensure safe operation conditions for its users.

Current baby monitor wearables on the market are heavily medical-focused, which can often induce anxiety rather than alleviate it. HALO introduces a new wellness-centric concept to this market. The fundamental rationale driving these system requirements is the psychological insight that "stressed parents equal sick babies." Therefore, the system is scoped to prioritize contextual insights (e.g., "Hunger Detected") over raw, uninterpreted medical data, aiming to actively reduce caregiver fatigue and false alarms.

## 1.2 Desired Behaviour

At a high level, HALO is designed as a wearable infant monitor that, once powered on and properly worn, continuously tracks key biosignals using embedded sensors. These signals include heart rate, skin temperature, and audio from the surrounding environment, with a focus on detecting and analysing crying. The system processes the audio stream to detect cry events, filter out background noise, and classify the cry into a few meaningful categories (e.g., no cry, mild discomfort, strong distress). When it detects a significant or high-urgency condition, such as sustained crying or a pattern consistent with pain, it generates a clear alert for the caregiver through the companion app and/or on-device indicators, within a defined maximum response time. The physical design of the device must be safe and comfortable for infants, with no sharp edges, choking hazards, or unsafe surface temperatures, and the system as a whole is expected to operate reliably in a typical home environment, with acceptable latency, uptime, and battery life for real-world use. HALO is not meant to be a method of receiving medical diagnoses on an infants' health.

## 1.3 Stakeholders

| **Internal Stakeholders** | **Representative(s)**                                                        |
|---------------------------|------------------------------------------------------------------------------|
| Project Team              | Faraaz Ahmed, Manav Bal, Gavin Carroll, Armin Sound, Zac Velshi              |
| Project Supervisor        | Dr. Alan Wassyng, Dr. Tohid Didar                                            |
| Teaching Assistants       | Anthony Fabian, Vasily Kapustin (Primary), Nicholas Petrunti, Stefan Ramdhan |

#### Table 1.3.1. Internal Stakeholders 

| **External Stakeholders** | **Representative(s)**                                                                                                |
|---------------------------|----------------------------------------------------------------------------------------------------------------------|
| Caregivers                | Parents with infants of age 0 to 12 months.                                                                          |
| Device Users - Infants    | Infants who are intended to wear the device. Safety, comfort and the non-invasive nature of the system are critical. |

#### Table 1.3.2. External Stakeholders 

# 2. System Details

## 2.1 Glossary

<table>
<colgroup>
<col style="width: 27%" />
<col style="width: 72%" />
</colgroup>
<thead>
<tr class="header">
<th><strong>Item</strong></th>
<th><strong>Description</strong></th>
</tr>
<tr class="odd">
<th>HALO</th>
<th>Health Assurance for Little Ones; the overall system consisting of the wearable, firmware, backend and front-facing software</th>
</tr>
<tr class="header">
<th>Biometrics</th>
<th>Physiological signals such as heart rate or skin temperature</th>
</tr>
<tr class="odd">
<th>Wearable device</th>
<th>The device worn by the infant that constraints the sensors, PCBA and battery that drive the system</th>
</tr>
<tr class="header">
<th>PCBA</th>
<th>Circuit board with microcontroller, power management and wireless communication capabilities</th>
</tr>
<tr class="odd">
<th><p>Cry Classifier</p>
<p>Cry Event</p>
<p>Cry Class</p>
<p>Caregiver</p></th>
<th><p>The model subsystem that categorizes the infant crying into discrete causes</p>
<p>A time interval where the system has detected the infant is crying.</p>
<p>The category assigned to a cry event.</p>
<p>Person responsible for monitoring and responding to alerts/ notifications.</p></th>
</tr>
<tr class="header">
<th>Safe state</th>
<th>A state in which the device avoids dangerous behaviour and does not present misleading information</th>
</tr>
<tr class="odd">
<th>Alert/Notifications</th>
<th>A visible and/or audible notification presented to the caregiver via the user-facing application</th>
</tr>
<tr class="header">
<th>Firmware</th>
<th>Low-level software running on the microcontroller that interfaces with sensor and communication hardware</th>
</tr>
<tr class="odd">
<th>Companion app</th>
<th>The mobile or desktop application used by the caregiver to view alerts, status, and basic history.</th>
</tr>
<tr class="header">
<th>Event</th>
<th>A significant change or condition in the system or environment that may require a response (for example, “cry detected”, “battery low”, “Bluetooth disconnected”).</th>
</tr>
</thead>
<tbody>
</tbody>
</table>

#### Table 2.1.1. Definitions of the System

## 2.2 System Variables

The system variables will be used to specify the functional behaviour that the system will be designed to do.

### 2.2.1 Monitored Variables

These are independent variables that act as the input to the system.

<table>
<colgroup>
<col style="width: 28%" />
<col style="width: 21%" />
<col style="width: 13%" />
<col style="width: 36%" />
</colgroup>
<thead>
<tr class="header">
<th><strong>Variable</strong></th>
<th><strong>Identifier</strong></th>
<th><strong>Unit</strong></th>
<th><strong>Rationale</strong></th>
</tr>
<tr class="odd">
<th><p>Acoustic Signal</p>
<p>Skin Temperature</p>
<p>Heart rate</p>
<p>Device Temperature</p>
<p>Device Attachment</p>
<p>Communication Link</p>
<p>Battery</p></th>
<th><p>M1</p>
<p>M2</p>
<p>M3</p>
<p>M4</p>
<p>M5</p>
<p>M6</p>
<p>M7</p></th>
<th><p>dB</p>
<p>°C</p>
<p>BPM</p>
<p>°C</p>
<p>Boolean</p>
<p>Boolean</p>
<p>(%) or (V)</p></th>
<th><p>Detect sound level over time</p>
<p>Detect infant skin condition</p>
<p>Detect infant heart conditions</p>
<p>Detect overheating</p>
<p>Device attached/not attached</p>
<p>Connected/disconnected</p>
<p>Track battery life</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

#### Table 2.2.1. Monitored Variables

### 2.2.2 Controlled Variables

These are variables calculated the system will output based on the defined monitored variables.

<table>
<colgroup>
<col style="width: 28%" />
<col style="width: 21%" />
<col style="width: 12%" />
<col style="width: 37%" />
</colgroup>
<thead>
<tr class="header">
<th><strong>Variable</strong></th>
<th><strong>Identifier</strong></th>
<th><strong>Unit</strong></th>
<th><strong>Rationale</strong></th>
</tr>
<tr class="odd">
<th><p>Cry Detection</p>
<p>Cry Category</p>
<p>Caregiver Alert</p>
<p>Device Status</p></th>
<th><p>C1</p>
<p>C2</p>
<p>C3</p>
<p>C4</p></th>
<th><p>Boolean</p>
<p>Category</p>
<p>Urgency Level</p>
<p>LED State, app alert</p></th>
<th><p>Detected crying/not crying</p>
<p>Classification of detected cry</p>
<p>Communicate the current alert value (eg. none, warning, urgent)</p>
<p>Provide a simple way of determining device status (on/ off/ error)</p></th>
</tr>
<tr class="header">
<th>Safe Ambient Volume</th>
<th>C5</th>
<th>Boolean</th>
<th>Provide a simple way to determine if the environmental volume exceeds safe levels</th>
</tr>
</thead>
<tbody>
</tbody>
</table>

#### Table 2.2.2. Controlled Variables

### 2.2.3 Constant Variables

These are constant variables defined within the requirements to meet the specifications in this requirement.

| **Name**                                     | **Identifier** | **Value**                 | **Description**                                                                                                                                                      |
|----------------------------------------------|----------------|---------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Target infant age                            | K1             | 0–12 months               | Age range the device is designed and tested for. Outside this range, behaviour and safety are not guaranteed.                                                        |
| Nominal operating temperature                | K2             | 18–26 °C (ambient)        | Typical indoor ambient temperature range assumed for normal performance. Used as the reference for comfort and runtime expectations.                                 |
| Max safe device surface temperature          | K3             | 37 °C                     | Upper limit for any skin-contact surface during continuous use, chosen to avoid burns or irritation on infant skin.                                                  |
| Max continuous usage on body                 | K4             | 8 h                       | Maximum recommended continuous wear time before the caregiver is prompted to remove and check the device and the infant’s skin.                                      |
| Intended continuous operation (battery life) | K5             | ≥ 12 h                    | Target minimum runtime on a full charge under typical monitoring and alert conditions.                                                                               |
| Max average sound level                      | K6             | 50 dBA at infant location | Maximum long-term average ambient sound level considered acceptable. Above this, the system flags unsafe ambient volume and may raise C5 (safe-ambient-volume flag). |
| Max sensor timeout before alert              | K7             | 30 s                      | Maximum time that a critical sensor (e.g., microphone or temperature sensor) can be unresponsive or out of range before a sensor-fault alert is triggered.           |

#### Table 2.2.3. Constant Variables

## 2.3 Assumptions

There are system assumptions to be made about the conditions expected for this system to perform within.

| **ID** | **Assumption**                                                                                                                                     | **Rationale**                                                                                                                                                       |
|--------|----------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| AS-01  | The infant is in a non-extreme environment (typical indoor temperature and humidity).                                                              | Sensor accuracy, battery behaviour, and material safety are only guaranteed in normal indoor conditions.                                                            |
| AS-02  | The wearable is fitted according to the provided instructions and caregivers periodically check the fit.                                           | Proper fit is essential for accurate measurements and comfort. Incorrect fit can cause bad data or discomfort that the system itself can’t fully detect or prevent. |
| AS-03  | The device is not worn during charging.                                                                                                            | Charging increases electrical and thermal risk.                                                                                                                     |
| AS-04  | Firmware and off-device software are updated infrequently and only with tested, stable versions.                                                   | Stable, tested releases keep the analysed behaviour consistent and reduce the chance of introducing new unsafe faults mid-project.                                  |
| AS-05  | The cry classifier is trained on a representative sample of cries but may not be perfect; the system is designed to be conservative when uncertain | This acknowledges inevitable misclassifications and justifies conservative alert logic.                                                                             |
| AS-06  | HALO is supplementary to normal caregiving and does not replace human judgment or medical advice                                                   | It limits responsibility: caregivers remain the primary decision-makers, which lowers risk from users over-trusting the device.                                     |
| AS-07  | Caregivers have a network-enabled device (phone/laptop) that can access the app.                                                                   | Many requirements only make sense if caregivers can actually connect and view the data.                                                                             |
| AS-08  | The device is not used as a medical diagnostic tool.                                                                                               | Caregivers understand that it provides guidance, not diagnoses.                                                                                                     |

#### Table 2.3.1. Assumptions Table

# 3. Diagrams

## 3.1 Context Diagrams

![Figure](system_requirements_hazard_analysis_media/media/image1.png)

#### Figure 3.1.1 Context Diagram for HALO Infant Wellness System showing external components, monitored inputs (M1-M7) and controlled inputs (C1-C5) across system boundaries. 

The context diagram shown in Figure 1 shows the HALO Infant Wellness System as a block box entity surrounded by its external actors and environment. On the left, the Infant and Physical Environment are grouped as inputs to the HALO system. The infant provides the monitored physiological and acoustic signals, Acoustic Signal (M1), Skin Temperature (M2), and Heart Rate (M3). The physical environment of the system provides input related to Ambient Temperature and Ambient Noise, which will influence the monitored variables of the system. The power source provides power to the physical system and ensures charging capabilities.

Inside the system boundary, HALO monitors Device Temperature (M4), Device Attachment (M5), Communication Link Status (M6), and Battery Level (M7). These internal variables are used to validate safe operating conditions and reliable data communication.

The right side shows the Caregiver receiving the controlled inputs from the system. This includes Cry Detection (C1), indicating whether the child is crying or not, Cry Category (C2), if crying is detected what category of cry is it, Caregiver Alert (C3), to alert the caregiver of events, Device Status (C4), to report operational conditions, attachment status, and battery information. Finally Safe Ambient Volume (C5) is provided to the caregiver to ensure audio levels are safe for the infant.

## 3.2 Functional Decomposition Diagram

![Figure](system_requirements_hazard_analysis_media/media/image4.png)

#### Figure 2. Function Decomposition Diagram

Figure 2 shows the functional decomposition of the HALO system. At the top level, HALO’s purpose is to provide infant monitoring and alerts. This is broken down into five main functions: Acquire Signals, Detect and Classify Cry, Determine Caregiver Alert, Present Status to Caregiver, and Manage Power and Safety. Acquire Signals covers collecting acoustic and biometric inputs from the infant and device. Detect and Classify Cry uses these signals to decide whether the infant is crying and, if so, which cry category applies. Determine Caregiver Alert maps the current cry state and other conditions into an appropriate alert level. Present Status to Caregiver delivers this information through the companion app and on-device indicators. Manage Power and Safety oversees battery usage, device temperature, and entry into a safe state when operating limits or assumptions are violated.

# 4. Hazard Analysis

## 4.1 Introduction

The purpose of the hazard analysis is to identify and mitigate all potential risks associated with the system. This document will implement the Fault Tree Analysis (FTA) as the primary hazard analysis technique. The FTA will be used to break down the complex system into smaller subcomponents through a top-down, iterative process. This will allow easy identification of root hazards, ultimately leading to the development of the system's safety constraints and mitigation strategies.

## 4.2 Fault Tree Analysis

![Figure](system_requirements_hazard_analysis_media/media/image2.png)

#### Figure 4.2.1 - Fault Tree Analysis Part 1

![Figure](system_requirements_hazard_analysis_media/media/image3.png)

#### Figure 4.2.2 - Fault Tree Analysis Part 2

## 4.3 Derived Safety Requirements

| **Hazard**                                 | **Description**                                                                                           | **Ranking** | **Mitigation Strategies**                                                                                                                                                          |
|--------------------------------------------|-----------------------------------------------------------------------------------------------------------|-------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| H01 - Insufficient or biased training data | N/A                                                                                                       | Medium      | Collect data such that we have even distribution across class definitions, training/test/validation splits and evaluation methods such as model comparisons to ensure objectivity. |
| H02 - Corrupted Data                       | The AI is sent corrupted data from the wearable device.                                                   | High        | Create backups of files required for data transfer to prevent system failure as a result of corrupt data.                                                                          |
| H03 - Noise in recording                   | The wearable device sends an audio file with noise.                                                       | High        | Preprocess input audio files to normalize and reduce noise.                                                                                                                        |
| H04 - AI server timeout                    | N/A                                                                                                       | Medium      | Ensure system is capable of self reboot in timeout situations.                                                                                                                     |
| H05 - Fatigue from false positives         | Constant false positives results in the caregiver ignoring alerts.                                        | High        | Have caregiver provide feedback on alerts and notifications. Ensure models, and alerts have and maintain high accuracy.                                                            |
| H06 - Caregiver far from device            | The caregiver is a considerable distance away from their mobile device                                    | Medium      | Include physical indicators such as LEDs to ensure communication of urgent events to caregiver.                                                                                    |
| H07 - Caregiver asleep                     | The caregiver is resting.                                                                                 | Medium      | Create option for app to provide push notifications and audible alerts on physical device.                                                                                         |
| H08 - Failure to send alert - backend      | The backend code does not send the alert to the mobile device.                                            | Medium      | Employ a trial system and redundancies to ensure failures are noted and communicated to caregiver.                                                                                 |
| H09 - App crashed                          | App not opening, freezing, and or is in a software update.                                                | High        | Provide caregiver with meaningful error messages explaining crash cause. Have automated system reboots for crashes.                                                                |
| H10 - Wireless module failure              | N/A                                                                                                       | Medium      | Alert caregiver of wireless disconnection and failure.                                                                                                                             |
| H11 - Corrupted data packets               | N/A                                                                                                       | Medium      | Maintain backup of data required for transfer to allow for uncorrupted data transfer. Log multiple instances of the same event in the case of corrupted data.                      |
| H12 - Low power                            | N/A                                                                                                       | High        |                                                                                                                                                                                    |
| H13 - Microphone/sensor failure            | N/A                                                                                                       | High        | Have dual mic and sensor in the case of one failing, implementing redundancy.                                                                                                      |
| H14 - Battery depleted                     | N/A                                                                                                       | Medium      | Alert caregiver prior to system battery depletion, such that they can take action before total depletion.                                                                          |
| H15 - Wearable improperly fitted           | The device is fitted improperly such that microphone recording is of bad quality.                         | High        | Ensure the wearable is flexible with easy to apply connectors like magnets or velcro straps.                                                                                       |
| H-X1 - False Alarm Fatigue                 | Constant urgent alerts for non-critical events cause caregivers to ignore the system.                     | High        | A high ML confidence score is strictly required to trigger urgent alerts. The system shall utilize a 2-stage classifier design to filter ambient noise before classification.      |
| H-X2 - Reliance on Stale Data              | A dropped network connection leaves parents viewing outdated biometric data, assuming the infant is safe. | Medium      | The dashboard shall actively monitor connection health and immediately flag displayed data as "stale" if the connection drops.                                                     |
| H-X3 - Data Interception                   | N/A                                                                                                       | Low         | The system shall use secure communication protocols to protect all sensitive biometric and audio data in transit.                                                                  |

# 5. System Requirements

## 5.1. Requirements Nomenclature

The requirements presented in the sections below are given the following nomenclature: XX-YZZ. The ‘XX’ denotes the type of system requirement. The ‘Y’ represents whether the requirement is functional, non-functional or safety. Finally, the’ ZZ’ is a numerical ID given to each type of requirement beginning with 01.

| **Nomenclature Legend** |     |                                  |
|-------------------------|-----|----------------------------------|
| XX                      | MH  | Mechanical Requirements          |
|                         | HS  | Hardware and Sensor Requirements |
|                         | SW  | Software Requirements            |
| Y                       | F   | Functional Requirement           |
|                         | N   | Non-Functional Requirement       |
|                         | S   | Safety Requirement               |

#### Table 5.1.1. Requirements Nomenclature

## 5.2 Mechanical Requirements

| **TYPE** | **REQUIREMENT**                                                                                                                                                                         | **RATIONALE FOR REQUIREMENT**                                                                                                                                     | **LIKELIHOOD TO CHANGE** | **POSSIBLE CHANGE**                                                                                          | **RATIONAL FOR CHANGE**                                                                                                                                          |
|----------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------|--------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| MH-S01   | The wearable shall fully enclose the electronics with no sharp edges or hard protrusions accessible to the user.                                                                        | Protects the infant from cuts, impact injuries, and electrical shock, while wearing the device.                                                                   | Unlikely                 | N/A                                                                                                          | N/A                                                                                                                                                              |
| MH-S02   | All materials external to the wearable shall be non-toxic, and suitable for prolonged skin contact.                                                                                     | Avoid irritation, allergic reactions and toxic exposure during extended use                                                                                       | Unlikely                 | N/A                                                                                                          | N/A                                                                                                                                                              |
| MH-S03   | No component smaller than the standard choking-hazard test size shall be able to detach under normal or expected wear.                                                                  | Reduces risk of choking if the infant pulls, chews, or drops the device.                                                                                          | Unlikely                 | N/A                                                                                                          | N/A                                                                                                                                                              |
| MH-S04   | The external surface temperature of any skin-contact region of the wearable should not exceed max safe device temperature (K3) during normal operational and foreseeable single faults. | Prevents thermal discomfort or burns to the infant                                                                                                                | Medium                   | Adjust the maximum operating temperature.                                                                    | Thermal testing may show different realistic limits or better ways to dissipate heat.                                                                            |
| MH-S05   | The housing and sensor mounting shall provide moisture resistance to prevent sweat, drool, and small spills from reaching exposed conductors.                                           | Minimizes short-circuit and corrosion risk in normal infant environments.                                                                                         | Medium                   | Refine “sufficient” by referencing a basic ingress level or specific test.                                   | It may be desired that a more measurable metric requirement is tied to a specific test procedure.                                                                |
| MH-S06   | The device enclosure and strap must be manufactured from medical-grade or food-grade silicone-based materials.                                                                          | Infant skin is highly susceptible to contact dermatitis and abrasion. Utilizing hypoallergenic materials prevents localized injury and rash.                      | Unlikely                 | None anticipated.                                                                                            | This is a non-negotiable physical safety requirement to prevent injury; any alternative material would require identical, rigorous medical-grade certifications. |
| MH-S07   | The wearable node must be placed on the infant's ankle and feature a strictly minimized physical footprint.                                                                             | Ankle placement ensures the maximum physical distance from the infant's head and vital organs, minimizing exposure to electronic emissions and localized heating. | Unlikely                 | None anticipated.                                                                                            | This is an absolute physical safety constraint driven by the vulnerabilities of infants; altering placement introduces unacceptable risks.                       |
| MH-F01   | The mechanical design shall securely retain the PCBA, sensors, and battery so that they do not move relative to the enclosure during normal use.                                        | Stable component placement is needed for reliable sensing and to prevent internal damage.                                                                         | Medium                   | Split into two requirements: one for retention under mechanical loads, one for maintaining sensor alignment. | Separating retention and alignment may improve testability and traceability to different hazards.                                                                |
| MH-F02   | The wearable’s attachment method shall maintain intended sensor contact without causing excessive pressure on the infant.                                                               | Consistent contact is required for reliable sensing while avoiding circulation or comfort issues.                                                                 | Likely                   | Split into two requirements: one for maintaining contact, another for limiting pressure/tension.             | Separating performance and safety aspects can make individual requirements clearer and easier to verify.                                                         |
| MH-N01   | The overall mass and bulk of the wearable shall be low enough that it does not significantly impede typical infant movement or handling.                                                | Ensures the device remains comfortable and non-intrusive.                                                                                                         | Likely                   | Replace qualitative metric with a quantitative limit on mass and/or thickness.                               | Once real hardware is selected, more realistic numeric bounds can be set.                                                                                        |

*Table 5.2.1. Mechanical Requirements*

## 5.3 Hardware and Sensor Requirements

| **TYPE** | **REQUIREMENT**                                                                                                                                            | **RATIONALE FOR REQUIREMENT**                                                                                                                          | **LIKELIHOOD TO CHANGE** | **POSSIBLE CHANGE**                                                                                  | **RATIONAL FOR CHANGE**                                                                                                                                                     |
|----------|------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------|------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| HS-S01   | The power subsystem shall include overcharge, overdischarge, and overcurrent protection for the battery.                                                   | Reduces risk of overheating, swelling, or failure of the battery that could harm the infant.                                                           | Unlikely                 | Reference specific protection methods or chips instead of generic protection behaviour.              | After selecting a battery/protection IC, requirement to be altered for clearer verification.                                                                                |
| HS-S02   | The hardware shall detect when the device is connected to external power and expose this status to firmware.                                               | Charging changes electrical and thermal risk; firmware must know this state to enforce safe behaviour.                                                 | Unlikely                 | N/A                                                                                                  | N/A                                                                                                                                                                         |
| HS-S03   | The hardware/firmware interface shall provide a mechanism to monitor communication health for link-status detection.                                       | Link-health information is needed to detect communication loss and avoid showing stale data.                                                           | Medium                   | Split into separate requirements for measurement and failure counters, or make one of them optional. | As design evolves, clarity for one metric over another may be required.                                                                                                     |
| HS-F01   | The system shall acquire biometric data specifically via the MAX30102 (HR/SpO2/Temp) and INMP441 (Audio) ICs.                                              | These sensors provide the required I2C/I2S communication protocols, precision, and low-power draw needed to meet the system's functional requirements. | Unlikely                 | None anticipated.                                                                                    | The custom PCBA and schematic have been specifically designed around these IC footprints and communication lines. Changing them would require a complete hardware redesign. |
| HS-F02   | The system shall include a skin-temperature sensor covering the expected infant skin range with defined resolution and accuracy.                           | Temperature is a key biometric for detecting abnormal conditions; defining ranges and quality ensures usable data.                                     | Medium                   | Adjust accuracy and resolution targets or expand the temperature range.                              | Real sensor data limits may make the original accuracy unrealistic.                                                                                                         |
| HS-F03   | The system shall include an audio sensing subsystem (microphone) capable of sampling audio at a rate sufficient for cry classification                     | Audio is required input for the cry classifier that infers crying causes.                                                                              | Medium                   | Change the required sampling rate or add bandwidth/bit-depth constraints.                            | Experiments may show different audio quality is needed for robust classification.                                                                                           |
| HS-F04   | The system shall include a wireless communication module capable of sending monitored and processed data to the backend at defined intervals.              | Communication is required to make data and alerts available to caregivers.                                                                             | Medium                   | Specify a particular communication technology or minimum data rate/packet size.                      | Final architecture and power budget may force a specific wireless standard and performance level.                                                                           |
| HS-F05   | The hardware shall expose sensor-status signals such that firmware can identify sensor faults.                                                             | Detectable faults allow the system to avoid using invalid data and to trigger safe-state behaviour.                                                    | Medium                   | Split into per-sensor requirements.                                                                  | Per-sensor requirements can be mapped more directly to specific tests and hazards related to that sensor.                                                                   |
| HS-N01   | The battery and power system shall support continuous monitoring for at least a specified minimum runtime on a full charge                                 | Ensures the device is practical for real use and aligns with project expectations on operating time.                                                   | Likely                   | Adjust to a more realistic value once power consumption is measured                                  | Early power estimates may be optimistic. Runtime targets may need to be reduced or increased.                                                                               |
| HS-N02   | The hardware shall allow measurement of battery voltage (or equivalent state-of-charge signal) with enough resolution for useful battery-level estimation. | Enables low-battery alerts and safe shutdown decisions.                                                                                                | Likely                   | Convert a qualitative metric into a numeric resolution and tolerance.                                | After selecting the ADC and voltage-sensing circuit, you can write a more precise, testable requirement.                                                                    |

*Table 5.3.1. Hardware and Sensor Requirements*

## 5.4 Software Requirements

| **TYPE** | **REQUIREMENT**                                                                                                                                    | **RATIONALE FOR REQUIREMENT**                                                                                                                                             | **LIKELIHOOD TO CHANGE** | **POSSIBLE CHANGE**                                                                                        | **RATIONAL FOR CHANGE**                                                                                                                                                         |
|----------|----------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------|------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| SW-S01   | The system shall require a specific numerical confidence threshold (e.g., \>0.7) from the Stage 1 classifier to trigger Stage 2 or a user alert.   | Necessary to mitigate Hazard H-10 (False Alarm Fatigue) by ensuring only high-confidence distress signals wake the system or alert the caregiver.                         | Likely                   | The exact numerical value of the confidence threshold will be adjusted up or down.                         | As the system collects more real-world infant audio in varying noisy environments, the threshold needs continuous fine-tuning to perfectly balance sensitivity and specificity. |
| SW-S02   | The software shall analyze heart-rate and temperature trends over time and raise alerts when values or trends exceed defined limits.               | Trend detection can catch sustained or rapidly changing biometrics that a single reading might miss.                                                                      | Medium                   | Separate trend analysis into two requirements (HR trends and temperature trends) with different windows.   | Different signals may require different time windows and thresholds once more data is collected.                                                                                |
| SW-S03   | The software shall detect stale data and mark data as unavailable rather than displaying it as current.                                            | Avoids misleading caregivers with old information when the link or device has failed.                                                                                     | Low                      | Adjust the timeout or define different timeouts for different data types.                                  | Testing may show some signals tolerate longer delays, while others need stricter freshness.                                                                                     |
| SW-S04   | In safe state, the software shall stop updating normal status indicators and present a clear fault indication to the caregiver.                    | Prevents the interface from looking “normal” when the system is actually in a faulted condition.                                                                          | Low                      | Relax the requirement to allow some non-critical information to remain visible in a safe state.            | After UI design, you may want to still show historical data or guidance while clearly indicating the fault.                                                                     |
| SW-F01   | The software shall acquire and timestamp data from all active sensors at their specified sampling rates.                                           | Time-aligned data from all sensors is the basis for trends, classification, and alerts.                                                                                   | Medium                   | Split into separate requirements per sensor with individual rates.                                         | Makes each requirement more precise and easier to verify when actual sensor specs are finalized.                                                                                |
| SW-F02   | The software shall perform basic preprocessing on audio before cry classification.                                                                 | Reduces noise and improves classifier performance by giving it cleaner input features.                                                                                    | Medium                   | Replace generic with a specific list of required steps or metrics.                                         | Once the model pipeline is chosen, the exact preprocessing required can be determined.                                                                                          |
| SW-F03   | The software shall classify audio segments into at least three cry-related classes and an “uncertain/other” class.                                 | Provides the core user-facing feature while explicitly handling low-confidence or unknown cases.                                                                          | Medium                   | Change the number or names of classes.                                                                     | Real data or expert feedback may show different class boundaries are more meaningful or achievable.                                                                             |
| SW-F04   | The software shall package sensor and analysis results and transmit them to the backend at intervals not exceeding a specified transmission period | Ensures the caregiver interface receives sufficiently frequent updates.                                                                                                   | Medium                   | Allow transmission rate to depend on system mode instead of a single global limit.                         | Power measurements may justify slower updates in low-battery mode to extend runtime.                                                                                            |
| SW-F05   | The system shall classify distress into three primary categories: Hunger, Discomfort, Exhaustion.                                                  | These are the most common, non-medical causes of infant crying, aligning with the product's goal of providing contextual wellness insights rather than medical diagnoses. | Likely                   | The expansion or refinement of the classification categories (e.g., separating "Pain" from "Discomfort").  | As the ML model matures and validation accuracy consistently exceeds the 0.90 goal, the system may become capable of distinguishing more granular distress signals.             |
| SW-N01   | The software shall ensure end-to-end latency from sensing to display does not exceed a defined maximum.                                            | Bounded latency improves user trust and supports timely responses to alerts.                                                                                              | Medium                   | Relax or tighten the latency limit, or define separate limits for live view vs historical graphs.          | Measured performance and user feedback may reveal that stricter or looser bounds are more appropriate.                                                                          |
| SW-N02   | The software shall require user authentication for access to the caregiver interface and use secure protocols for data transfer.                   | Protects sensitive infant data and reduces risk of unauthorized reading or tampering.                                                                                     | Medium                   | Separate authentication and transport security into two requirements, or specify a particular auth method. | Implementation details may drive a need for more explicit, testable metrics.                                                                                                    |
| SW-N03   | The system shall capture and evaluate microphone audio in 4-6 second continuous processing windows.                                                | Provides sufficient audio context for the ML model to accurately extract Mel Spectrogram features without causing excessive processing delays.                            | Likely                   | The processing window duration may be shortened or lengthened.                                             | Optimization of network latency and battery consumption may require adjusting this window depending on the ESP32's real-world data payload capabilities.                        |
| SW-N04   | The software shall utilize a 2-stage logic flow (Binary Cry Detection followed by Multi-class categorization).                                     | Deeply tied to power management (keeping the ESP32 in a low-power state) and user-experience (preventing ambient noise from triggering heavy processing).                 | Unlikely                 | None anticipated.                                                                                          | Changing this architecture would require a complete firmware rewrite and invalidate the power-budget strategy necessary to hit the 12-hour battery target.                      |

*Table 5.4.1. Software Requirements*

# 6. Undesired Event Handling

The specific hazards are analyzed and specified in section 4.3. Tables 5.2.1 Mechanical Requirements, 5.3.1 Hardware/Sensor Requirements and 5.4.1 Software Requirements outline in detail our safety requirements to mitigate hazards from the hazard analysis. We group undesired events into three main categories:

*Inputs/outputs outside design limits.*

Examples include abnormal HR/temperature, overheated device, very noisy audio, stale data.

These relate to hazards like misclassification, stale/incorrect information, and excessive false alarms. Hardware and sensor requirements (HSF/HSS) ensure we measure key variables and expose fault signals, while software safety requirements (SWS) require trend checks, conservative thresholds, stale-data detection, and safe-state transitions. The goal is that out-of-range inputs trigger alerts or safe shutdown, not “normal-looking” outputs.

*Unexpected system states or internal failures.*

Examples include firmware crashes, repeated sensor errors, loss of wireless link, unsafe charging or power faults.

These correspond to hazards around loss of monitoring and thermal/electrical risk. Mechanical safety requirements (MHS) limit temperature and mechanical integrity, hardware requirements (HSS) add battery and charging protection, and software requirements mandate fault detection, watchdogs, and entry into a defined safe state with clear fault indication.

*Human error, misuse, and security issues.*

Examples include incorrect attachment, ignoring alerts, treating HALO as a medical device, or unauthorized access.

Mechanical requirements (MHF/MHS) promote comfortable, stable attachment, while software non-functional requirements (SWN) enforce authentication, secure communication, logging, clear UI messaging, and disclaimers. Software safety requirements ensure low-confidence or uncertain outputs are shown conservatively to reduce the risk of misleading caregivers.

# 7. References

"IEEE Standard for Wearable Consumer Electronic Devices--Overview and Architecture," in *IEEE Std 360-2022* , vol., no., pp.1-35, 25 April 2022, doi: 10.1109/IEEESTD.2022.9762855.

Abstract: Wearable Consumer Electronic Devices (Wearables) are given an overview, terminology, and categorization in this standard. An architecture for a series of standard specifications that define technical requirements and testing methods for different aspects of wearables--from basic security and suitableness of wear to various functional areas, such as health, fitness, and infotainment--is further outlined.

keywords: {IEEE Standards;Consumer electronics;Safety;Information security;Computer architecture;Mobile communication;Classification algorithms;Wearable devices;application;architecture;classification;IEEE 360;information security;reliability;safety;software;wearable;wireless},

URL: [<u>https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber=9762855&isnumber=9762854</u>](https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber=9762855&isnumber=9762854)

# 8. Revision History

| **Version** | **Date**         | **Author(s)** | **Notes**                                                                                                                                       |
|-------------|------------------|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0         | Nov 18, 2025     | Group 20      | Final Revision for Rev 0 submission.                                                                                                            |
| 1.1         | Mar 12, 2025     | Group 20      | Purpose and scope updates to outline product differentiation and design rationale (section 1.1)                                                 |
| 1.2         | Mar 14, 2025     | Group 20      | Derived safety requirements updates to include false alarm fatigue, reliance on stale data and data interception (section 4.3)                  |
| 1.3         | Mar 15, 2025     | Group 20      | Changing likelihood and descriptions of requirement changes: SW-S01, SW-N03, MH-S06, HW-F01 and adding new ones: SW-F05, MH-S06, MH-S07, SW-N04 |
| **2.0**     | **Mar 18, 2026** | **Group 20**  | **Final Revision for Rev 1 submission.**                                                                                                        |
