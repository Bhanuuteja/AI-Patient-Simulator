from app.pipeline.conversation import Conversation


def main():

    convo = Conversation()

    print("=" * 60)
    print("Patient Simulator")
    print("=" * 60)

    while True:

        receptionist = input("\nReceptionist: ")

        if receptionist.lower() == "exit":
            break

        patient = convo.reply(receptionist)

        print("\nPatient:", patient)

    transcript = convo.save_transcript()

    print(f"\nTranscript saved to {transcript}")


if __name__ == "__main__":
    main()