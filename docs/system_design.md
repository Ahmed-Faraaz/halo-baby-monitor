# System Design for Rev 1

**Course:** MECHTRON 4TB6  
**Project:** Group 20 - HALO  
**Date:** 2026-03-18  
**Authors:** Faraaz Ahmed, Manav Bal, Gavin Carroll, Armin Sound, Zac Velshi

# 1. Introduction

## 1.1 Purpose and Scope

The purpose of this document is to define the technical architecture and detailed design for the HALO system. The scope of this design includes the selection of hardware components for the WSN (Wearable Sensing Node), the structure of the server-side machine learning backend, and the implementation of the web-based caregiver interface. This document serves as the primary technical blueprint for system implementation and verification, covering software modules and hardware interfaces that trace back to a specific functional and safety requirement.

## 1.2 System Background

The development of HALO is driven by the goal of improving infant safety and reducing caregiver stress through real-time health insights. Current market solutions are often limited to passive audio or video monitoring, which frequently leaves parents guessing the specific cause of an infant's distress. HALO addresses this by providing a dedicated wearable monitor that tracks biometrics while using sound analysis to categorize crying patterns into moods such as hunger, pain, or illness. By integrating these sensors into a non-invasive form factor, we provide a proactive monitoring tool that offers more features than a standard baby monitor.

## 1.3 Document Roadmap

This document is structured into several key sections. Section 2 and 3 establish the design context and the mapping of physical variables to digital inputs. Section 4 outlines the hardware architecture and component rationale. The software architecture is presented in Sections 5 and 6, utilizing the Parnas module decomposition and detailed Module Interface Specifications (MIS) to define the internal system logic. The final sections cover traceability back to our requirements, operational procedures, and the overall rationale for our design choices.

# 2. System Overview

## 2.1 Context Diagram (HALO vs. Caregiver vs. Infant)

![Figure](system_design_media/media/image1.png)

The HALO system is designed to provide caregivers with continuous insights into an infant's wellness by monitoring biometrics and analyzing crying patterns. The system boundary involves interactions with three external entities: the infant, the caregiver, and the physical environment. The infant provides the raw input signals, such as heart rate, skin temperature, and acoustic data from crying. The caregiver interacts with the system to receive alerts and view health trends. Finally, the physical environment affects the system through ambient noise and temperature, which must be accounted for during data processing to ensure accurate classification. For this design, we are moving away from the "black-box" approach used in the requirements phase to a distributed architecture that splits responsibilities across hardware and software.

## 2.2 Sub-system Decomposition (The Wearable Node vs. The Mobile App)

To meet our goals of accurate data collection and low-latency alerts without making the wearable too bulky, we have decomposed HALO into three sub-systems.

The Wearable Sensing Node (WSN) is the embedded hardware that the infant wears. It uses an ESP32 to interface with the microphone and biometric sensors. Its primary job is to capture raw signals and handle power management. To save battery, the WSN does not run the full machine learning model; instead, it uses a simple loudness threshold to decide when to wake up the Wi-Fi module and stream data to the server. Items: inputs (mic/sensors/battery), outputs (audio buffer, vitals JSON, status LED), behaviour (state machine), constraints (battery, sampling, timeout).

The HALO Analytics Backend (HAB) is a Python-based server that handles the computational work. It receives the raw audio and biometric data from the wearable, processes the signals, and runs the cry classification model to determine the infant's state. It also maintains a database to log all events for historical review. Items: inputs (mic/sensors/battery), outputs (audio buffer, vitals JSON, status LED), behaviour (state machine), constraints (battery, sampling, timeout).

The Caregiver Web Interface (CWI) is the user-facing part of the system. We opted for a web-based application to ensure that caregivers can access the dashboard from any device with a browser. The interface displays real-time health metrics, the results of the cry classification, and manages the alert system to notify the caregiver of urgent events. Items: inputs (API responses), outputs (alerts/UI), behaviour (polling/update rules), constraints (refresh rate, offline mode)

## 2.3 Sub-system Interface Description 

The communication between these sub-systems is what allows HALO to function as a cohesive unit. The WSN and the HAB communicate over a local Wi-Fi network using HTTP POST requests. This was chosen because it is straightforward to implement on the ESP32 and provides enough bandwidth to send raw 16-bit PCM audio buffers to the server's API.

The interface between the HAB and the CWI is managed through a REST API. The web application pulls data from the backend to update the dashboard and check for new alerts. This split ensures that if the caregiver’s device loses connection, the backend continues to monitor and log data independently, maintaining system reliability.

# 3. System Variables and Mappings

This section defines the relationship between the physical environment and the digital logic of the HALO system. We utilize the 4-variable model to demonstrate how monitored variables from the requirements are translated into digital input variables, and how software output variables are mapped back to physical controlled variables

## 3.1 Monitored and Controlled Variables

To ensure traceability between the design and the original requirements, we have summarized the relevant system variables below. Monitored variables represent the physical states being tracked, while controlled variables represent the system's response to those states.

| **Variable Type** | **Identifier** | **Name**         | **Unit**      |
|-------------------|----------------|------------------|---------------|
| Monitored         | M1             | Acoustic Signal  | dB            |
| Monitored         | M2             | Skin Temperature | °C            |
| Monitored         | M3             | Heart Rate       | BPM           |
| Monitored         | M7             | Battery Level    | % or V        |
| Controlled        | C1             | Cry Detection    | Boolean       |
| Controlled        | C2             | Cry Category     | Category      |
| Controlled        | C3             | Caregiver Alert  | Urgency Level |
| Controlled        | C4             | Device Status    | State/LED     |

## 3.2 **M-I Mapping** (Monitored to Input)

The M-I mapping describes the conversion of physical signals into digital data types within the Wearable Sensing Node (WSN) firmware. Since we are using an ESP32, these mappings primarily involve digital protocols like I2S for audio and I2C for the biometric sensor, as well as the internal ADC for battery monitoring.

| **Monitored Variable** | **Input Variable** | **Hardware Peripheral** | **Mapping Description**                                                                                                |
|------------------------|--------------------|-------------------------|------------------------------------------------------------------------------------------------------------------------|
| Acoustic Signal (M1)   | audio_stream_buf   | I2S Digital Microphone  | Pressure waves are sampled at 16kHz with 16-bit resolution. Data is stored as a raw PCM buffer for transmission.       |
| Skin Temp (M2)         | skin_temp_val      | MAX30102 (I2C)          | The sensor's digital thermopile output is read over I2C and converted to a float value representing Celsius.           |
| Heart Rate (M3)        | bpm_count          | MAX30102 (I2C)          | The raw IR reflection intensity (PPG) is read via I2C. The firmware processes this signal to identify heart rate peak. |
| Battery (M7)           | batt_voltage       | ESP32 ADC               | Battery voltage is stepped down through a voltage divider and read by the 12-bit ADC to estimate the remaining charge. |

## 3.3 **O-C Mapping (**Output to Controlled**)** 

The O-C mapping explains how software decisions result in physical actions or information presented to the caregiver. Because HALO uses a web-based architecture, many of these controlled variables are implemented as dynamic updates on the web dashboard.

| **Output Variable** | **Controlled Variable** | **Hardware/Software Actor** | **Mapping Description**                                                                                                |
|---------------------|-------------------------|-----------------------------|------------------------------------------------------------------------------------------------------------------------|
| alert_level         | Caregiver Alert (C3)    | Web Application (CWI)       | A status code from the backend triggers browser-based visual and audible notifications for the caregiver.              |
| classification      | Cry Category (C2)       | Web Application (CWI)       | The result of the ML model (e.g., "Hungry") is displayed as a status label on the user's dashboard.                    |
| status_state        | Device Status (C4)      | WSN On-board LED            | The current state (e.g., "Low Battery" or "Active") is mapped to specific blink patterns on the device's physical LED. |
| volume_flag         | Safe Ambient Vol (C5)   | Web Application (CWI)       | If average dB stays above the K6 limit, the interface displays a warning icon regarding the environment.               |

## 3.4 System Constants

The constants defined here include both the physical limits from the requirements and the new design-specific parameters required for our Wi-Fi and audio sampling strategy.

| **Identifier** | **Name**            | **Value** | **Rationale**                                                                             |
|----------------|---------------------|-----------|-------------------------------------------------------------------------------------------|
| K5             | Target Battery Life | \> 12 h   | Ensures the device can monitor the infant through a full night.                           |
| K6             | Max Ambient Sound   | 55 dBA    | Safety limit defined to protect infant hearing health.                                    |
| K7             | Sensor Timeout      | 30 s      | Maximum duration a sensor can be unresponsive before a fault alert is raised.             |
| D1             | Sampling Frequency  | 16000 Hz  | Minimum rate required for effective audio feature extraction for the ML model.            |
| D2             | Audio Resolution    | 16-bit    | Standard depth for capturing sufficient audio detail in raw PCM format.                   |
| D3             | Wakeup Threshold    | -26 dBFS  | The sound level intensity required to trigger the WSN to begin streaming data over Wi-Fi. |

# 4. Hardware Design 

## 4.1 Hardware Architecture Diagram

The hardware architecture has been bifurcated into two distinct sub-systems to isolate data acquisition from heavy computational processing. The system diagram consists of the following isolated blocks communicating via Bluetooth Low Energy (BLE):

***Sub-System 1: Wearable Node (Data Acquisition)***

- **Microcontroller:** Nordic nRF52810 SoC (BLE transmitter).

- **Sensors:** MAX30101 (HR/SpO2/Temp via I2C), MEMS Microphone (Audio via I2S).

- **Power:** 100mAh 401230 LiPo Battery, ultra-low Iq LDO, Tag-Connect SWD programming interface.

***Sub-System 2: Base Station Dock (Processing & Relay)***

- **Microcontroller:** ESP32 SoC (Dual-core processor, BLE receiver, Wi-Fi transmitter).

- **Storage:** SD Card Module (SPI interface).

- **Power Management:** 5V Wall Power, MCP73831 Charge Controller (provides 5V/charging interface to the Wearable Node when docked).

## 4.2 Component Selection & Rationale

**4.2.1 The Wearable Node (Data Acquisition)**

To satisfy strict safety and form-factor constraints, the wearable node acts solely as a low-power data collection and transmission hub.

- **Microcontroller (Nordic nRF52810):** Selected to strictly enforce the ultra-low power budget. Operating purely on BLE, it accepts a 1.8V input and utilizes an internal DC/DC converter to step down to 1.3V for internal logic. This drastically reduces active current draw compared to Wi-Fi enabled alternatives. To maximize BLE transmission range to the dock without increasing power, the custom PCBA utilizes a ceramic chip antenna with a tuned 50-ohm impedance matching network (C20, R7, C21).

- **Programming Interface (Tag-Connect):** Standard programming headers were eliminated to satisfy minimized physical footprint constraints. The board utilizes a Tag-Connect footprint for SWD programming (SWDIO/SWDCLK), requiring zero vertical height on the PCBA and using only flat surface pads interfaced via pogo pins.

- **Biometric Sensor (MAX30101):** The integrated Green LED achieves superior light penetration through thicker infant skin at the ankle. Capacitors C18/C19 are placed close to the IC to smooth out large current spikes generated by LED pulses. It utilizes a dedicated hardware INT (Interrupt) pin to asynchronously wake the nRF52810 only when a complete data packet is ready for transmission, maximizing processor sleep time.

- **Audio Sub-System (MEMS Microphone):** Selected for an Acoustic Overload Point (AOP) of \>120dB to prevent signal clipping during peak distress (100-110dB), and an SNR of \>60dB so internal noise does not mask low-volume fussing. When the nRF52810 halts the clock signal, the microphone enters a hardware sleep mode, dropping current consumption from \<1mA to \<10µA.

- **Node Power Delivery**: An ultra-low Quiescent Current (Iq) Low Dropout (LDO) regulator steps down the 3.0V-4.2V battery voltage to a clean 1.8V. The ultra-low Iq ensures a quiet power plane, preventing electrical noise from interfering with sensitive biometric readings.

**4.2.2 The Base Station Dock (Processing & Transmission)**

The Base Station Dock offloads all heavy computation and power-intensive network transmission from the wearable.

- **Microcontroller (ESP32):** Selected for its dual-core processing capability and dual-radio (BLE + Wi-Fi) architecture. Core 0 handles the continuous BLE data stream from the nRF52810. Core 1 buffers the audio and runs the 2-Stage ML Classifier (Cry Detection and Categorization). The ESP32 then utilizes its Wi-Fi radio to push the processed contextual insights and biometrics to the Web Application.

- **Local Storage (SD Card Module):** Integrated via SPI to handle the undesired event of internet connectivity loss. If the home Wi-Fi drops, the ESP32 buffers the processed classification logs and raw biometric trends to the SD Card, transmitting the backlog to the WebApp once the connection is restored.

- D**ock Charging Interface (MCP73831):** The dock houses the charge controller for the wearable. It takes 5V from the wall adapter. A 33 kOhm resistor on the PROG pin hardware-limits the charge current to 30mA (Constant Current) to ensure safe, slow charging of the wearable's small 100mAh cell before tapering into Constant Voltage (CV) mode at 4.2V.

## 4.3 Hardware Traceability to Safety Requirements

The bifurcated hardware design directly maps to the established system safety and functional requirements:

- **MH-S07 (Minimized Footprint & Infant Safety):** Traces directly to the selection of the Tag-Connect SWD interface and the removal of the ESP32 and SD card from the wearable. By offloading processing to the Dock, the wearable PCBA is reduced to the absolute minimum dimensions required for the nRF52810 and sensors, reducing physical intrusion and impact risk.

- **MH-S04 (Thermal & Electrical Safe Limits):** Traces to the MCP73831 charging IC placed on the Dock. Hardcoding the charge limit to 30mA via the 33 kOhm resistor prevents rapid charging, entirely mitigating the risk of the 100mAh LiPo overheating or swelling.

- **SW-S03 (Stale Data / Disconnect Handling):** Traces to the architectural split. The Wearable Node contains *no* local storage. If the BLE link breaks, the Node simply stops transmitting, forcing the Dock/WebApp to immediately flag the data as "Stale" rather than presenting delayed logs. Conversely, if the Wi-Fi link breaks, the Dock's SD Card acts as a secure local buffer, ensuring no historical health data is permanently lost.

- **System Constant K5 (12-Hour Battery Life):** Traces to the combined use of the nRF52810 (1.3V logic), the ultra-low Iq LDO, and the hardware sleep states of the MEMS microphone and MAX30101. By removing the Wi-Fi radio and ML processing from the battery-powered node, the 100mAh cell can sustain continuous biometric sampling for the required 12-hour sleep cycle.

# 5. Software Design: Module Guide (The "Parnas" approach)

The software design for the HALO system is developed using the principle of information hiding, as proposed by David Parnas. The primary objective of this module decomposition is to reduce system complexity and ensure that changes in one part of the system, such as a hardware peripheral or a specific algorithm, do not require widespread modifications to the entire codebase. By encapsulating "secrets" within specific modules, we improve the maintainability and scalability of the project.

## 5.1 Module Hierarchy

The following table provides the decomposition of the HALO software into a hierarchy of modules. These modules are categorized based on their primary roles: hiding the details of the hardware interface, encapsulating specific system behaviors, or managing the overall decision logic of the software.

![Figure](system_design_media/media/image2.png)

## 5.2 Module Descriptions

This section describes the individual modules in detail, focusing on the specific "secret" each module hides and the "service" it provides to the rest of the system.

### 

### **5.2.1 Hardware Hiding Modules**

The Sensor Interface Module is responsible for managing the low-level communication with our physical peripherals. Its secret is the specific register maps and timing requirements for the MAX30102 and MAX30205 sensors, as well as the I2S configuration for the microphone. By using this module, the rest of the software does not need to know whether a sensor is connected via I2C or SPI, as it only interacts with high-level functions that return processed values like heart rate or temperature.

The Network Communication Module hides the complexities of the Wi-Fi driver and the HTTP/1.1 protocol. It manages the connection state, handles re-authentication if the local network drops, and formats our sensor data into JSON objects for the backend. Its primary service is providing a reliable "send" function that allows the device to offload data without the main application logic needing to understand network handshakes.

### **5.2.2 Behavior Hiding Modules**

The Signal Pre-processing Module handles the transformation of raw sensor inputs into clean data features. For the acoustic data, it hides the specific digital filters and windowing functions used to isolate frequencies associated with infant crying. This ensures that if we decide to change our filtering technique later to improve accuracy, the change is contained entirely within this module.

The Machine Learning Classifier is a critical module located on our backend server. Its secret is the internal structure of the trained model and the specific weights used for inference. It provides a service that takes in pre-processed audio features and returns a probability-based classification of the infant's state, such as "Hungry" or "Discomfort."

The Data Persistence Module encapsulates our database logic. It hides the specific schema and the query language used to store and retrieve events. This allows the system to log biometrics and cry events seamlessly, providing a standardized way for the web interface to request historical data for trend analysis.

### **5.2.3 Software Decision Modules**

The Alert Management Module implements the core safety and notification logic of HALO. Its secret is the set of logic rules and thresholds (such as K6 and K7) used to determine when a situation is urgent. It monitors the outputs from the ML classifier and biometric sensors to decide if a caregiver alert should be raised, downgraded, or dismissed.

The Web Dashboard Module manages the user experience on the caregiver's browser. It hides the implementation details of how data is rendered on the screen. It acts as the primary consumer of the backend API, translating system states into the visual cues and notifications that the caregiver sees.

# 6. Module Interface Specifications

The Module Interface Specification (MIS) acts as a technical agreement between the different parts of the HALO system. By defining exactly how each module is accessed, we can develop the Nordic nRF52810 wearable firmware, the ESP32 Base Station firmware, and the Python backend at the same time without worrying about how the other side is written. For each module, we have defined the responsibility, the implementation "secret," and the specific access programs that other modules use to interact with it.

## 6.1 Wearable Controller Module

The Wearable Controller is the central coordinator for the embedded software running on the Nordic nRF52810 wearable node. It is responsible for managing the hardware initialization, polling the I2C/I2S sensors, and maintaining strict power budgets. The secret of this module is the internal state machine that governs when the device transitions from an ultra-low-power monitoring state to an active Bluetooth Low Energy (BLE) transmission state. By keeping this logic hidden, we can easily tweak the sampling frequency without affecting how the Base Station receives the data. This module explicitly contains no local storage, directly supporting our requirements for minimized footprint and battery efficiency (K5).

| **Access Program**     | **Parameters** | **Return Type** | **Semantics (Description)**                                                                                                               |
|------------------------|----------------|-----------------|-------------------------------------------------------------------------------------------------------------------------------------------|
| wsn_init               | None           | boolean         | Initializes all hardware peripherals (MAX30101, INMP441) and sets the initial state to IDLE. Returns true if sensors respond.             |
| wsn_execute            | None           | void            | The main loop that reads the acoustic signal M1. It relies on hardware interrupts to wake the SoC only when a threshold is met.           |
| wsn_get_status         | None           | int             | Returns the current operational state (e.g., SLEEP, SENSING, TRANSMITTING) to monitor the power budget.                                   |
| wsn_emergency_shutdown | None           | void            | Forces the device into a low-power safe state if the Device Temperature (M4) exceeds the safety limit K3.                                 |
| wsn_transmit_ble       | sensor_payload | boolean         | Packages the collected biometric data and audio buffer into a minimized payload and transmits it via BLE to the Base Station Dock.        |
| wsn_handle_disconnect  | None           | void            | Ceases all data acquisition and transmission if the BLE connection drops, ensuring no data is locally queued on the battery-powered node. |

## 6.2 ML Classifier Module

The ML Classifier Module is a server-side component located in the HALO Analytics Backend (HAB). Its primary responsibility is to take raw audio data and turn it into a meaningful classification for the caregiver. The secret of this module is the neural network architecture and the signal processing pipeline used to extract features like Mel-frequency cepstral coefficients (MFCCs) from the audio. Because this logic is encapsulated, we can improve our model's accuracy on the server over time without ever needing to update the firmware on the wearable device (AS-04).

| **Access Program** | **Parameters** | **Return Type** | **Semantics (Description)**                                                                                           |
|--------------------|----------------|-----------------|-----------------------------------------------------------------------------------------------------------------------|
| hab_classify       | raw_audio_buf  | string          | Processes the raw 16-bit PCM audio sent by the wearable and returns the Cry Category (C2) as a string.                |
| hab_get_confidence | None           | float           | Provides the confidence score for the last classification. This is used to filter out low-certainty results (SW-S01). |
| hab_update_model   | model_path     | boolean         | Loads a new set of weights or a different model architecture into memory for future inference requests.               |
| hab_trend_analysis | vitals_data    | int             | Analyzes heart rate (M3) and temperature (M2) trends to determine if the Caregiver Alert (C3) should be escalated.    |

## 6.3 Communication Module

The Communication Module handles the networking stack on the ESP32, specifically managing the connection to the local Wi-Fi network and the transmission of data to the HALO Analytics Backend (HAB). Its primary secret is the implementation of the Wi-Fi driver and the formatting of HTTP/1.1 headers required for RESTful communication. By isolating these networking details, the Wearable Controller can simply pass data structures to this module without needing to manage handshakes or re-connection logic. This module is responsible for satisfying requirement HS-F04 by ensuring a stable data link between the hardware and the server.

| **Access Program**   | **Parameters**  | **Return Type** | **Semantics (Description)**                                                                                                                        |
|----------------------|-----------------|-----------------|----------------------------------------------------------------------------------------------------------------------------------------------------|
| comm_init            | ssid, pass      | boolean         | Configures the Wi-Fi station mode and attempts to join the network. Returns true if an IP address is successfully assigned.                        |
| comm_receive_ble     | None            | byte\[\]        | Listens for and accepts incoming data payloads from the paired nRF52810 wearable node.                                                             |
| comm_post_vitals     | json_payload    | int             | Transmits biometric data (M2, M3) to the HAB via an HTTP POST request. Returns the server response code (e.g., 200).                               |
| comm_stream_audio    | byte\[\] buffer | int             | Sends the raw 16-bit PCM audio buffer to the backend's inference endpoint. This is triggered by the controller when the loudness threshold is met. |
| comm_get_link_status | None            | boolean         | Checks the current status of the Wi-Fi connection and server reachability to update the Communication Link (M6) variable.                          |
| comm_buffer_to_sd    | json_payload    | boolean         | Writes data logs to the local SPI SD Card if comm_get_link_status indicates the Wi-Fi connection is currently down.                                |

## 6.4 Web UI Module

The Web UI Module manages the caregiver's interface and is responsible for data visualization and alert presentation. Its secret is the frontend rendering logic and the specific polling frequency used to request updates from the HALO Analytics Backend. Rather than the server pushing data directly to the client, this module is designed to pull the latest Cry Category (C2) and Caregiver Alert (C3) status at regular intervals. This ensures that the interface remains responsive and can gracefully handle periods of network latency or server downtime without crashing the user's browser.

| **Access Program**   | **Parameters** | **Return Type** | **Semantics (Description)**                                                                                                                    |
|----------------------|----------------|-----------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| ui_refresh_dashboard | None           | void            | Triggers a full fetch of the latest biometric trends and system status from the HAB to update the user's graphs and indicators.                |
| ui_display_alert     | alert_code     | void            | Translates the Caregiver Alert (C3) urgency level into visual cues, such as flashing icons or audible browser notifications.                   |
| ui_check_audio_env   | None           | void            | Monitors the Safe Ambient Vol (C5) flag from the backend and displays an environmental warning if the threshold K6 is exceeded.                |
| ui_authenticate_user | credentials    | boolean         | Manages the login process for the caregiver to ensure that only authorized individuals can access the infant's health data (SW-N02).           |
| ui_flag_stale_data   | None           | void            | Immediately greys out biometric values and overlays a "Connection Lost" warning if the backend reports a dropped wearable connection (SW-S03). |

# 7. Traceability and Requirements Mapping 

This section ensures that every engineering decision made in the design phase is tied directly back to the initial requirements and the safety analysis. It is our way of proving that the architecture we have built actually solves the problems identified in the first term. By mapping our specific design modules to the system-level requirements, we can verify that no functionality has been overlooked during the transition from "what" the system does to "how" it does it.

## 7.1 Traceability to System Requirements

The following table demonstrates how the software modules and hardware components defined in this document satisfy the functional and non-functional requirements established in our Rev 0 System Requirements Specification.

| **Requirement ID** | **Requirement Name**    | **Design Component / Module** | **Implementation Note**                                                          |
|--------------------|-------------------------|-------------------------------|----------------------------------------------------------------------------------|
| HS-F03             | Audio Sensing Subsystem | Wearable Controller           | Configures the I2S bus for the INMP441 digital microphone to capture raw audio.  |
| HS-F01             | Heart-rate Sensing      | Wearable Controller           | Interfaces with the MAX30102 sensor via I2C to obtain pulse data.                |
| HS-F02             | Skin-temperature Sensor | Wearable Controller           | Interfaces with the MAX30205 to monitor infant surface temperature.              |
| HS-F04             | Wireless Communication  | Communication Module          | Implements the Wi-Fi stack and HTTP POST logic to send data to the HAB.          |
| SW-F03             | Cry Classification      | ML Classifier Module          | Processes the audio buffer on the server to categorize cry events (C2).          |
| SW-N01             | End-to-end Latency      | Triggered Sampling Strategy   | Minimizes data overhead by only transmitting when the loudness threshold is met. |
| SW-N02             | User Authentication     | Web UI Module                 | Restricts access to sensitive infant health data via a login interface.          |

## 7.2 Traceability to Safety Requirements 

A key part of the HALO design is mitigating the risks identified during our Hazard Analysis. This mapping shows how our design modules specifically implement the mitigation strategies and safety requirements (SRs) needed to maintain a safe operating environment for the infant.

| **Hazard ID** | **Hazard Description** | **Mitigating Design Module** | **Safety Requirement / Design Feature**                                                |
|---------------|------------------------|------------------------------|----------------------------------------------------------------------------------------|
| H03           | Noise in recording     | ML Classifier Module         | Includes a pre-processing step to filter background noise before inference.            |
| H05           | False positive fatigue | ML Classifier Module         | Implements confidence score logic to suppress low-certainty alerts (SW-S01).           |
| H09           | Web App Crash          | Web UI Module                | Uses automated error handling to present fault indications (C4) to the user (SW-S04).  |
| H10           | Wireless failure       | Communication Module         | Detects link loss and flags data as "stale" on the dashboard (SW-S03).                 |
| H12           | Low power              | Wearable Controller          | Monitors battery voltage (M7) and triggers low-battery alerts via the web interface.   |
| H13           | Sensor failure         | Wearable Controller          | Includes a status check function to detect if I2C/I2S peripherals become unresponsive. |

# 8. System Performance and Operations

This section describes the operational lifecycle of the HALO system, starting from the initial power-on sequence to the handling of unexpected hardware or network failures. By defining these procedures, we ensure the system meets the high-level reliability and safety goals established in our requirements.

## 8.1 Initialization and Startup Sequence

When the Wearable Sensing Node (WSN) is powered on, it follows a pre-defined Power-On Self-Test (POST) to ensure all subsystems are operational before monitoring begins. This sequence prevents the system from providing misleading or "stale" data to the caregiver if a sensor has failed during storage or handling.

The startup begins with the initialization of the ESP32’s I2C and I2S buses. The firmware queries the unique IDs of the MAX30102 and MAX30205 sensors; if these sensors do not respond within the time limit (K7), the system enters a fault state and signals the error via the on-board LED (C4). Once the local hardware is verified, the Communication Module attempts to join the local Wi-Fi network using the stored credentials. After establishing a network link, the WSN sends a "System Ready" heartbeat to the HALO Analytics Backend (HAB). Monitoring only officially commences once the HAB returns an acknowledgment, confirming that the ML models are loaded and ready for inference (AS-04).

## 8.2 Performance Compliance (Timing/Accuracy)

To ensure the system is useful in a real-world home environment, we have designed the software and hardware to meet specific timing and accuracy benchmarks. Our primary performance metric is end-to-end latency (SW-N01), which we define as the time from the start of a cry event (M1) to the alert appearing on the Caregiver Web Interface (C3). By using a triggered sampling strategy where the WSN only transmits when sound exceeds threshold D3, we significantly reduce the Wi-Fi "on-time." This not only helps us meet the 12-hour battery life target (K5) but also ensures that network bandwidth is available for the high-speed transmission of the raw 16-bit PCM buffers needed for accurate classification.

The ML Classifier on the backend is tuned for high recall to ensure that genuine distress events are not missed. However, to satisfy safety requirement SW-S01, the system only escalates to a high-urgency alert if the inference confidence score exceeds a defined threshold. If the confidence is low, the system logs the event as "Uncertain" to avoid "false alarm fatigue" for the caregiver (H05).

## 8.3 Normal and Undesired Event Handling

Under normal operation, the system cycles between a low-power "Listen" state and an active "Transmission" state. However, because HALO is a safety-critical monitor, the design must account for hardware failures and environmental disruptions. We handle these undesired events by transitioning the system into a "Safe State" where the user is explicitly notified that monitoring is compromised.

| **Undesired Event**     | **Detection Method**                       | **System Action**                                                                                                                    |
|-------------------------|--------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------|
| **Wi-Fi Disconnection** | comm_get_link_status returns false.        | The WSN attempts to reconnect for 60 seconds. If failure persists, the local LED (C4) flashes red to alert the caregiver.            |
| **Sensor Timeout**      | No I2C response for \> 30s (K7).           | The system stops data transmission and sends a "Sensor Fault" packet to the HAB before shutting down the sensing loop.               |
| **Low Battery**         | ADC reading (M7) drops below 10%.          | The Web Interface (CWI) triggers a persistent notification, and the WSN enters a ultra-low power mode to protect the LiPo cell.      |
| **Server Timeout**      | HTTP POST returns an error or no response. | The WSN buffers the last 5 seconds of vitals and retries. If the server is unreachable, the CWI displays a "Server Offline" warning. |
| **Device Overheating**  | temp_val (M4) exceeds 37 C (K3).           | The WSN immediately terminates Wi-Fi and sensor power to prevent skin irritation, fulfilling safety requirement MH-S04.              |

# 9. Design Rationale and Assumptions

This section outlines the technical justifications for our high-level design choices and the assumptions we’ve made about the operating environment. Documenting these decisions is important for explaining why we chose specific technologies over common alternatives and how those choices directly support the project goals of Group 20.

## 9.1 Technical Assumptions

To ensure the HALO system operates as intended, we have made several assumptions regarding the infrastructure and the user’s environment. These assumptions allow us to focus on the core monitoring and classification logic without over-engineering for extreme or unlikely edge cases.

**Network Availability:** We assume that the caregiver has a stable local Wi-Fi network with sufficient bandwidth to handle 16-bit PCM audio streaming. This is necessary for the WSN to offload data to the HAB server.

**Browser Compatibility:** We assume the caregiver’s device (laptop, tablet, or smartphone) runs a modern web browser that supports standard REST API polling and real-time UI updates.

**Server Uptime:** Since the machine learning classification happens on the HAB, we assume the backend server is continuously powered and accessible via the local network during monitoring sessions.

**Proper Fitting:** As noted in our requirements, we assume the caregiver follows the fitting instructions to ensure the sensors maintain the skin contact required for accurate heart rate (M3) and temperature (M2) readings.

## 9.2 Rationale for Major Decisions

The following table summarizes the primary design choices made for the HALO system and the engineering logic behind them.

| **Decision**               | **Selection**          | **Rationale**                                                                                                                                                                                   |
|----------------------------|------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Communication Protocol** | Wi-Fi (HTTP POST)      | Chosen over Bluetooth (BLE) to simplify the data pipeline. Wi-Fi allows the wearable to send high-bandwidth raw audio directly to the server without needing a smartphone to act as a bridge.   |
| **ML Implementation**      | Server-side Inference  | Offloading the cry classification to a Python-based server allows us to use more complex and accurate models that would exceed the memory and processing limits of the ESP32.                   |
| **Audio Format**           | Raw 16-bit PCM         | Sending uncompressed audio prevents loss of detail during feature extraction. It also reduces the computational load on the ESP32 compared to running an MP3 or Opus encoder.                   |
| **User Interface**         | Web-based Application  | A web app ensures the caregiver can monitor the infant from any device without needing to install specific mobile OS versions, making the system more accessible and easier to maintain.        |
| **Sampling Strategy**      | Triggered Transmission | Only sending data when the loudness threshold (D3) is met allows the device to stay in a low-power state most of the time, which is essential for hitting our 12-hour battery life target (K5). |

# 10. References

\[1\] "IEEE Standard for Wearable Consumer Electronic Devices—Overview and Architecture," IEEE Std 360-2022, pp. 1-35, Apr. 2022, doi: 10.1109/IEEESTD.2022.9762855.

\[2\] Espressif Systems, "ESP32-WROOM-32 Datasheet," v3.0, 2023. \[Online\]. Available: [<u>https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf</u>](https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf).

\[3\] Analog Devices / Maxim Integrated, "MAX30102: High-Sensitivity Pulse Oximeter and Heart-Rate Sensor for Wearable Health," Rev. 2, Dec. 2021. \[Online\]. Available: [<u>https://www.analog.com/media/en/technical-documentation/data-sheets/max30102.pdf</u>](https://www.analog.com/media/en/technical-documentation/data-sheets/max30102.pdf).

\[4\] Analog Devices / Maxim Integrated, "MAX30205: Human Body Temperature Sensor," Rev. 1, 2020. \[Online\]. Available: [<u>https://www.analog.com/media/en/technical-documentation/data-sheets/max30205.pdf</u>](https://www.analog.com/media/en/technical-documentation/data-sheets/max30205.pdf).

\[5\] TDK InvenSense, "INMP441: Digital I2S Microphone Datasheet," Rev. 1.1, 2022. \[Online\]. Available: [<u>https://invensense.tdk.com/wp-content/uploads/2015/02/INMP441.pdf</u>](https://invensense.tdk.com/wp-content/uploads/2015/02/INMP441.pdf).

\[6\] F. Ahmed, M. Bal, G. Carroll, A. Sound, and Z. Velshi, "HALO System Requirements and Hazard Analysis," Group 20, McMaster University, Nov. 2025.

\[7\] Python Software Foundation, "FastAPI Documentation," 2025. \[Online\]. Available: [<u>https://fastapi.tiangolo.com/</u>](https://fastapi.tiangolo.com/).

\[8\] TensorFlow, "TensorFlow Lite for Microcontrollers," 2024. \[Online\]. Available: [<u>https://www.tensorflow.org/lite/microcontrollers</u>](https://www.tensorflow.org/lite/microcontrollers).

# 11. Revision History

| **Version** | **Date**         | **Author(s)** | **Notes**                                                                                                                                             |
|-------------|------------------|---------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1.0         | Dec 21, 2025     | Group 20      | Final Revision for Rev 0 submission.                                                                                                                  |
| 1.1         | Mar 12, 2025     | Zac V.        | Updated component selection and rationale section to reflect node-dock separation and hardware selection (section 4)                                  |
| 1.2         | Mar 14, 2025     | G. Carroll    | Updated wearable controller module (section 6) to address undesired event handling and data flow constraints. Sections 6.1, 6.2, 6.3 and 6.4 updated. |
| **2.0**     | **Mar 18, 2026** | **Group 20**  | **Final Revision for Rev 1 submission.**                                                                                                              |
