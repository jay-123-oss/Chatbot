import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";


export default function Message({ message }) {


    const [copied,setCopied] = useState(false);


    const isUser = message.role === "user";



    async function copyMessage(){


        await navigator.clipboard.writeText(
            message.text || ""
        );


        setCopied(true);


        setTimeout(()=>{

            setCopied(false);

        },1500);

    }





    return (

        <div
            className={
                isUser
                ?
                "message-row user"
                :
                "message-row assistant"
            }
        >


            {
                !isUser &&
                (
                    <div className="message-avatar">
                        🤖
                    </div>
                )
            }



            <div className="message-content">


                <div className="message-bubble">


                    <ReactMarkdown

                        remarkPlugins={[
                            remarkGfm
                        ]}


                        components={{

                            code({
                                inline,
                                className,
                                children,
                                ...props
                            }){


                                if(inline){

                                    return (

                                        <code
                                            className="inline-code"
                                            {...props}
                                        >

                                            {children}

                                        </code>

                                    )

                                }


                                return (

                                    <pre className="code-block">

                                        <code
                                            className={className}
                                        >

                                            {children}

                                        </code>

                                    </pre>

                                )

                            }


                        }}

                    >

                        {message.text || ""}

                    </ReactMarkdown>


                </div>



                {
                    !isUser &&
                    (

                    <div className="message-actions">


                        <button
                            onClick={copyMessage}
                        >

                            {
                                copied
                                ?
                                "✓ Copied"
                                :
                                "📋 Copy"
                            }

                        </button>



                        <button>

                            🔄 Regenerate

                        </button>


                    </div>

                    )
                }


            </div>



            {
                isUser &&
                (

                    <div className="message-avatar user-avatar">

                        👤

                    </div>

                )
            }



        </div>

    );

}