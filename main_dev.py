import argparse
import os

from app.utils.config import config_dict, set_config
from app.ui.ui_service import UIService    

if __name__ == "__main__":
    # get args
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", choices=list(config_dict.keys()), default="dev")
    args = parser.parse_args() 

    # load config
    os.environ["ENV"] = args.env
    set_config(args.env)
    from app.utils.config import config

    # launch the app
    service = UIService(debug=True)
    # `demo` is a predefined name used for hot reloading
    # It will report: AttributeError: module '__main__' has no attribute 'demo',
    # if `demo` is not defined inside __main__
    demo = service.body 
    service.launch(
        url=config.HOST, 
        port=config.PORT, 
        share=config.SHARE,
        inbrowser=True,
    )
