import { useRef, useState } from "react";


export default function ChatInput({
    onSend,
    disabled
}) {


    const [value,setValue] = useState("");

    const textareaRef = useRef(null);



    function resizeTextarea(){

        const textarea =
        textareaRef.current;


        if(textarea){

            textarea.style.height="auto";

            textarea.style.height =
            textarea.scrollHeight + "px";

        }

    }





    function handleChange(e){

        setValue(e.target.value);

        resizeTextarea();

    }





    function submitMessage(){


        if(!value.trim() || disabled){

            return;

        }


        onSend(value.trim());


        setValue("");


        setTimeout(()=>{

            resizeTextarea();

        },10);

    }





    function handleSubmit(e){

        e.preventDefault();

        submitMessage();

    }






    function handleKeyDown(e){


        if(
            e.key==="Enter" &&
            !e.shiftKey
        ){

            e.preventDefault();

            submitMessage();

        }

    }






    return (

        <form
            className="chat-input-container"
            onSubmit={handleSubmit}
        >



            <button
                type="button"
                className="input-icon-button"
            >

                📎

            </button>





            <textarea

                ref={textareaRef}

                className="chatgpt-input"

                value={value}

                onChange={handleChange}

                onKeyDown={handleKeyDown}

                placeholder="Message AI Assistant..."

                rows={1}

                disabled={disabled}

            />





            <button
                type="button"
                className="input-icon-button"
            >

                🎤

            </button>





            <button

                type="submit"

                className="send-button"

                disabled={
                    disabled ||
                    !value.trim()
                }

            >

                ↑

            </button>




        </form>

    );

}